"""
Model relationships module to handle circular imports between models.
All relationship definitions are consolidated here to avoid circular dependencies.
"""

# This module should be imported after all model classes are defined
# to avoid circular import issues


def configure_relationships():
    """Configure all model relationships to avoid circular imports."""
    from sqlalchemy.orm import relationship

    # Import models here to avoid circular imports
    from app.models.user import User
    from app.models.donor import DonorPreferences, DonorTaxInformation, DonorProfile
    from app.models.donation import Donation, RecurringDonation
    from app.models.payment import PaymentMethod, PaymentTransaction
    from app.models.financial import TaxReceipt

    # User relationships
    User.donor_preferences = relationship("DonorPreferences", back_populates="user", uselist=False)
    User.donor_tax_info = relationship("DonorTaxInformation", back_populates="user", uselist=False)
    User.donor_profile = relationship("DonorProfile", back_populates="user", uselist=False)
    User.donations = relationship("Donation", back_populates="donor")
    User.recurring_donations = relationship("RecurringDonation", back_populates="donor")
    User.payment_methods = relationship("PaymentMethod", back_populates="user")
    User.payment_transactions = relationship("PaymentTransaction", back_populates="user")

    # Donor relationships
    DonorPreferences.user = relationship("User", back_populates="donor_preferences")
    DonorTaxInformation.user = relationship("User", back_populates="donor_tax_info")
    DonorProfile.user = relationship("User", back_populates="donor_profile")

    # Donation relationships
    Donation.donor = relationship("User", back_populates="donations")
    Donation.recurring_donation = relationship("RecurringDonation", back_populates="donations")
    Donation.tax_receipt = relationship("TaxReceipt", back_populates="donations")

    # RecurringDonation relationships
    RecurringDonation.donor = relationship("User", back_populates="recurring_donations")

    # Payment relationships
    PaymentMethod.user = relationship("User", back_populates="payment_methods")
    PaymentTransaction.user = relationship("User", back_populates="payment_transactions")

    # TaxReceipt relationships
    TaxReceipt.donations = relationship("Donation", back_populates="tax_receipt")


# Note: Relationships should be configured after all models are imported
# This is typically done in the main application setup