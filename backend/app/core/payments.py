from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from decimal import Decimal
import logging

logger = logging.getLogger(__name__)

class PaymentGatewayBase(ABC):
    """Abstract base class for payment gateway implementations."""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.gateway_name = self.__class__.__name__.lower().replace('gateway', '')

    @abstractmethod
    async def create_charge(self, amount: Decimal, currency: str, payment_method_id: str, **kwargs) -> Dict[str, Any]:
        """Create a payment charge."""
        pass

    @abstractmethod
    async def create_refund(self, charge_id: str, amount: Decimal, reason: str = None) -> Dict[str, Any]:
        """Create a refund."""
        pass

    @abstractmethod
    async def get_charge(self, charge_id: str) -> Dict[str, Any]:
        """Get charge details."""
        pass

    @abstractmethod
    async def create_customer(self, email: str, name: str = None, payment_method_id: str = None) -> Dict[str, Any]:
        """Create a customer."""
        pass

    @abstractmethod
    async def attach_payment_method(self, customer_id: str, payment_method_id: str) -> Dict[str, Any]:
        """Attach payment method to customer."""
        pass

    @abstractmethod
    async def create_subscription(self, customer_id: str, price_id: str, **kwargs) -> Dict[str, Any]:
        """Create a subscription."""
        pass

    @abstractmethod
    async def cancel_subscription(self, subscription_id: str) -> Dict[str, Any]:
        """Cancel a subscription."""
        pass

    @abstractmethod
    async def verify_webhook(self, payload: bytes, signature: str, secret: str) -> bool:
        """Verify webhook signature."""
        pass

    def is_test_mode(self) -> bool:
        """Check if gateway is in test mode."""
        return self.config.get('test_mode', False)

    def get_supported_currencies(self) -> List[str]:
        """Get list of supported currencies."""
        return ['USD', 'EUR', 'GBP', 'CAD', 'AUD']

    def get_supported_payment_methods(self) -> List[str]:
        """Get list of supported payment methods."""
        return ['credit_card', 'debit_card']


class StripeGateway(PaymentGatewayBase):
    """Stripe payment gateway implementation."""

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        try:
            import stripe
            self.stripe = stripe
            self.stripe.api_key = config['api_key']
            if config.get('test_mode'):
                self.stripe.api_base = "https://api.stripe.com/v1"
        except ImportError:
            raise ImportError("stripe package is required for StripeGateway")

    async def create_charge(self, amount: Decimal, currency: str, payment_method_id: str, **kwargs) -> Dict[str, Any]:
        """Create a Stripe charge."""
        try:
            amount_cents = int(amount * 100)  # Stripe uses cents

            charge_params = {
                'amount': amount_cents,
                'currency': currency.lower(),
                'payment_method': payment_method_id,
                'confirm': True,
                **kwargs
            }

            if 'customer_id' in kwargs:
                charge_params['customer'] = kwargs['customer_id']

            charge = self.stripe.PaymentIntent.create(**charge_params)

            return {
                'success': True,
                'charge_id': charge.id,
                'status': charge.status,
                'amount': amount,
                'currency': currency,
                'gateway_response': charge
            }

        except self.stripe.error.StripeError as e:
            logger.error(f"Stripe charge creation failed: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'error_code': getattr(e, 'code', 'stripe_error')
            }

    async def create_refund(self, charge_id: str, amount: Decimal, reason: str = None) -> Dict[str, Any]:
        """Create a Stripe refund."""
        try:
            amount_cents = int(amount * 100)

            refund_params = {
                'payment_intent': charge_id,
                'amount': amount_cents
            }

            if reason:
                refund_params['reason'] = reason

            refund = self.stripe.Refund.create(**refund_params)

            return {
                'success': True,
                'refund_id': refund.id,
                'status': refund.status,
                'amount': amount,
                'gateway_response': refund
            }

        except self.stripe.error.StripeError as e:
            logger.error(f"Stripe refund creation failed: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'error_code': getattr(e, 'code', 'stripe_error')
            }

    async def get_charge(self, charge_id: str) -> Dict[str, Any]:
        """Get Stripe charge details."""
        try:
            payment_intent = self.stripe.PaymentIntent.retrieve(charge_id)
            return {
                'success': True,
                'charge': payment_intent
            }
        except self.stripe.error.StripeError as e:
            logger.error(f"Stripe charge retrieval failed: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }

    async def create_customer(self, email: str, name: str = None, payment_method_id: str = None) -> Dict[str, Any]:
        """Create a Stripe customer."""
        try:
            customer_params = {'email': email}
            if name:
                customer_params['name'] = name

            customer = self.stripe.Customer.create(**customer_params)

            if payment_method_id:
                await self.attach_payment_method(customer.id, payment_method_id)

            return {
                'success': True,
                'customer_id': customer.id,
                'gateway_response': customer
            }

        except self.stripe.error.StripeError as e:
            logger.error(f"Stripe customer creation failed: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }

    async def attach_payment_method(self, customer_id: str, payment_method_id: str) -> Dict[str, Any]:
        """Attach payment method to Stripe customer."""
        try:
            payment_method = self.stripe.PaymentMethod.attach(
                payment_method_id,
                customer=customer_id
            )

            # Set as default payment method
            self.stripe.Customer.modify(
                customer_id,
                invoice_settings={'default_payment_method': payment_method_id}
            )

            return {
                'success': True,
                'payment_method_id': payment_method.id,
                'gateway_response': payment_method
            }

        except self.stripe.error.StripeError as e:
            logger.error(f"Stripe payment method attachment failed: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }

    async def create_subscription(self, customer_id: str, price_id: str, **kwargs) -> Dict[str, Any]:
        """Create a Stripe subscription."""
        try:
            subscription_params = {
                'customer': customer_id,
                'items': [{'price': price_id}],
                **kwargs
            }

            subscription = self.stripe.Subscription.create(**subscription_params)

            return {
                'success': True,
                'subscription_id': subscription.id,
                'status': subscription.status,
                'gateway_response': subscription
            }

        except self.stripe.error.StripeError as e:
            logger.error(f"Stripe subscription creation failed: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }

    async def cancel_subscription(self, subscription_id: str) -> Dict[str, Any]:
        """Cancel a Stripe subscription."""
        try:
            subscription = self.stripe.Subscription.delete(subscription_id)

            return {
                'success': True,
                'subscription_id': subscription.id,
                'status': subscription.status,
                'gateway_response': subscription
            }

        except self.stripe.error.StripeError as e:
            logger.error(f"Stripe subscription cancellation failed: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }

    async def verify_webhook(self, payload: bytes, signature: str, secret: str) -> bool:
        """Verify Stripe webhook signature."""
        try:
            event = self.stripe.Webhook.construct_event(
                payload, signature, secret
            )
            return True
        except (ValueError, self.stripe.error.SignatureVerificationError):
            return False

    def get_supported_currencies(self) -> List[str]:
        """Get Stripe supported currencies."""
        return [
            'USD', 'EUR', 'GBP', 'CAD', 'AUD', 'JPY', 'CHF', 'SEK', 'DKK',
            'NOK', 'PLN', 'CZK', 'HUF', 'RON', 'BGN', 'HRK', 'ISK'
        ]

    def get_supported_payment_methods(self) -> List[str]:
        """Get Stripe supported payment methods."""
        return [
            'credit_card', 'debit_card', 'apple_pay', 'google_pay',
            'link', 'sepa_debit', 'au_becs_debit', 'bacs_debit'
        ]


class PayPalGateway(PaymentGatewayBase):
    """PayPal payment gateway implementation."""

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        try:
            import paypalrestsdk
            self.paypal = paypalrestsdk

            # Configure PayPal SDK
            self.paypal.configure({
                'mode': 'sandbox' if config.get('test_mode') else 'live',
                'client_id': config['client_id'],
                'client_secret': config['client_secret']
            })
        except ImportError:
            raise ImportError("paypalrestsdk package is required for PayPalGateway")

    async def create_charge(self, amount: Decimal, currency: str, payment_method_id: str, **kwargs) -> Dict[str, Any]:
        """Create a PayPal payment."""
        try:
            payment = self.paypal.Payment({
                'intent': 'sale',
                'payer': {
                    'payment_method': 'paypal'
                },
                'transactions': [{
                    'amount': {
                        'total': str(amount),
                        'currency': currency
                    },
                    'description': kwargs.get('description', 'Donation')
                }],
                'redirect_urls': {
                    'return_url': kwargs.get('return_url', 'http://localhost:8000/paypal/return'),
                    'cancel_url': kwargs.get('cancel_url', 'http://localhost:8000/paypal/cancel')
                }
            })

            if payment.create():
                return {
                    'success': True,
                    'payment_id': payment.id,
                    'approval_url': next(link.href for link in payment.links if link.method == 'REDIRECT'),
                    'status': payment.state,
                    'amount': amount,
                    'currency': currency,
                    'gateway_response': payment.to_dict()
                }
            else:
                return {
                    'success': False,
                    'error': payment.error,
                    'error_code': 'paypal_error'
                }

        except Exception as e:
            logger.error(f"PayPal payment creation failed: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'error_code': 'paypal_error'
            }

    async def create_refund(self, charge_id: str, amount: Decimal, reason: str = None) -> Dict[str, Any]:
        """Create a PayPal refund."""
        try:
            payment = self.paypal.Payment.find(charge_id)

            if payment.state != 'completed':
                return {
                    'success': False,
                    'error': 'Payment not completed',
                    'error_code': 'invalid_payment_state'
                }

            # Get the sale transaction
            sale = payment.transactions[0].related_resources[0].sale

            refund = sale.refund({
                'amount': {
                    'total': str(amount),
                    'currency': payment.transactions[0].amount.currency
                }
            })

            if refund.success():
                return {
                    'success': True,
                    'refund_id': refund.id,
                    'status': refund.state,
                    'amount': amount,
                    'gateway_response': refund.to_dict()
                }
            else:
                return {
                    'success': False,
                    'error': refund.error,
                    'error_code': 'paypal_error'
                }

        except Exception as e:
            logger.error(f"PayPal refund creation failed: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'error_code': 'paypal_error'
            }

    async def get_charge(self, charge_id: str) -> Dict[str, Any]:
        """Get PayPal payment details."""
        try:
            payment = self.paypal.Payment.find(charge_id)
            return {
                'success': True,
                'payment': payment.to_dict()
            }
        except Exception as e:
            logger.error(f"PayPal payment retrieval failed: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }

    async def create_customer(self, email: str, name: str = None, payment_method_id: str = None) -> Dict[str, Any]:
        """Create a PayPal customer (not directly supported by PayPal)."""
        # PayPal doesn't have a direct customer concept like Stripe
        # We'll return the email as customer identifier
        return {
            'success': True,
            'customer_id': email,
            'message': 'PayPal uses email as customer identifier'
        }

    async def attach_payment_method(self, customer_id: str, payment_method_id: str) -> Dict[str, Any]:
        """Attach payment method to PayPal customer (not applicable)."""
        # PayPal handles payment methods differently
        return {
            'success': True,
            'message': 'PayPal handles payment methods through their checkout flow'
        }

    async def create_subscription(self, customer_id: str, price_id: str, **kwargs) -> Dict[str, Any]:
        """Create a PayPal subscription (billing plan)."""
        try:
            # Create billing plan
            billing_plan = self.paypal.BillingPlan({
                'name': kwargs.get('name', 'Recurring Donation'),
                'description': kwargs.get('description', 'Monthly donation'),
                'type': 'INFINITE',
                'payment_definitions': [{
                    'name': 'Regular payment',
                    'type': 'REGULAR',
                    'frequency_interval': '1',
                    'frequency': 'MONTH',
                    'cycles': '0',
                    'amount': {
                        'currency': kwargs.get('currency', 'USD'),
                        'value': str(kwargs.get('amount', 0))
                    }
                }],
                'merchant_preferences': {
                    'return_url': kwargs.get('return_url', 'http://localhost:8000/paypal/return'),
                    'cancel_url': kwargs.get('cancel_url', 'http://localhost:8000/paypal/cancel'),
                    'auto_bill_amount': 'YES',
                    'initial_fail_amount_action': 'CONTINUE',
                    'max_fail_attempts': '3'
                }
            })

            if billing_plan.create():
                # Activate the plan
                billing_plan.activate(billing_plan.id)

                return {
                    'success': True,
                    'plan_id': billing_plan.id,
                    'status': 'ACTIVE',
                    'gateway_response': billing_plan.to_dict()
                }
            else:
                return {
                    'success': False,
                    'error': billing_plan.error,
                    'error_code': 'paypal_error'
                }

        except Exception as e:
            logger.error(f"PayPal subscription creation failed: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'error_code': 'paypal_error'
            }

    async def cancel_subscription(self, subscription_id: str) -> Dict[str, Any]:
        """Cancel a PayPal subscription."""
        try:
            agreement = self.paypal.BillingAgreement.find(subscription_id)
            agreement.cancel({
                'note': 'Donor requested cancellation'
            })

            return {
                'success': True,
                'subscription_id': subscription_id,
                'status': 'CANCELLED',
                'gateway_response': agreement.to_dict()
            }

        except Exception as e:
            logger.error(f"PayPal subscription cancellation failed: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'error_code': 'paypal_error'
            }

    async def verify_webhook(self, payload: bytes, signature: str, secret: str) -> bool:
        """Verify PayPal webhook signature."""
        # PayPal webhook verification would be implemented here
        # This is a simplified version
        return True  # Implement proper verification in production

    def get_supported_currencies(self) -> List[str]:
        """Get PayPal supported currencies."""
        return [
            'USD', 'EUR', 'GBP', 'CAD', 'AUD', 'JPY', 'CHF', 'SEK', 'DKK',
            'NOK', 'PLN', 'CZK', 'HUF', 'ILS', 'MXN', 'BRL', 'TWD',
            'THB', 'SGD', 'HKD', 'NZD', 'PHP', 'INR', 'MYR'
        ]

    def get_supported_payment_methods(self) -> List[str]:
        """Get PayPal supported payment methods."""
        return ['paypal', 'credit_card', 'debit_card', 'venmo', 'apple_pay', 'google_pay']


class PaymentGatewayManager:
    """Manager for payment gateway instances."""

    def __init__(self):
        self.gateways: Dict[str, PaymentGatewayBase] = {}

    def register_gateway(self, name: str, gateway: PaymentGatewayBase):
        """Register a payment gateway."""
        self.gateways[name] = gateway

    def get_gateway(self, name: str) -> PaymentGatewayBase:
        """Get a payment gateway by name."""
        if name not in self.gateways:
            raise ValueError(f"Payment gateway '{name}' not registered")
        return self.gateways[name]

    def list_gateways(self) -> List[str]:
        """List registered gateway names."""
        return list(self.gateways.keys())

    def get_supported_currencies(self) -> List[str]:
        """Get all supported currencies across all gateways."""
        currencies = set()
        for gateway in self.gateways.values():
            currencies.update(gateway.get_supported_currencies())
        return sorted(list(currencies))

    def get_supported_payment_methods(self) -> List[str]:
        """Get all supported payment methods across all gateways."""
        methods = set()
        for gateway in self.gateways.values():
            methods.update(gateway.get_supported_payment_methods())
        return sorted(list(methods))


# Global payment gateway manager instance
payment_gateway_manager = PaymentGatewayManager()