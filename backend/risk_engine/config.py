"""Central tuning point for deterministic signal patterns and risk weights."""

from .models import SignalDefinition


SIGNAL_DEFINITIONS: dict[str, SignalDefinition] = {
    "impersonation": SignalDefinition("impersonation", "A caller claims to represent a trusted person or organization.", "HIGH", 20, ("from your bank", "bank employee", "bank security", "bank representative", "calling from the bank", "police officer", "government officer")),
    "urgency": SignalDefinition("urgency", "The caller creates pressure to act before verification.", "MEDIUM", 15, ("act now", "immediately", "urgent", "right now", "within minutes")),
    "fear_threat": SignalDefinition("fear_threat", "A threat of loss, penalty, or harm is used to pressure action.", "HIGH", 25, ("account will be suspended", "account suspended", "blocked", "block hone wala", "block ho jayega", "account block", "arrest", "penalty", "lose access", "legal action")),
    "credential_request": SignalDefinition("credential_request", "The caller requests a credential that should remain private.", "CRITICAL", 45, ("otp", "one-time password", "pin", "password", "cvv", "verification code")),
    "financial_request": SignalDefinition("financial_request", "The caller requests money or an account transaction.", "HIGH", 20, ("transfer money", "send money", "make a payment", "pay now", "bank transfer", "transaction", "registration ke liye", "rupees bhejne")),
    "suspicious_link": SignalDefinition("suspicious_link", "The caller directs the user to an unverified link or download.", "MEDIUM", 15, ("click this link", "open this link", "website link", "download the app", "visit this website", "link par click")),
    "remote_access_request": SignalDefinition("remote_access_request", "The caller asks for remote control of the user's device.", "HIGH", 25, ("remote access", "share your screen", "install anydesk", "install teamviewer", "control your phone")),
    "secrecy_request": SignalDefinition("secrecy_request", "The caller asks the user to hide the interaction from trusted people.", "MEDIUM", 15, ("keep this secret", "do not tell anyone", "don't tell anyone", "keep it confidential")),
    "identity_verification_pressure": SignalDefinition("identity_verification_pressure", "The caller frames account verification as necessary before it can be independently checked.", "MEDIUM", 15, ("verify your identity now", "complete kyc now", "verify your account now", "confirm your identity", "detected suspicious activity", "kyc expire ho gaya", "verify kariye")),
    "unusual_payment_method": SignalDefinition("unusual_payment_method", "The caller requests a hard-to-reverse or unusual payment method.", "HIGH", 25, ("gift card", "crypto", "cryptocurrency", "bitcoin", "voucher code", "cash deposit")),
}
