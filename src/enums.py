""""""""""""""""""""""""""""""""""""""""""""""""
"Enums - To be used on later version"""
""""""""""""""""""""""""""""""""""""""""""""""""

from enum import Enum

class Department(str, Enum):
    TECH_SUPPORT = "TECH_SUPPORT"
    ACCOUNT_ACCESS = "ACCOUNT_ACCESS"
    BILLING_SUPPORT = "BILLING_SUPPORT"
    PRODUCT_SUPPORT = "PRODUCT_SUPPORT"
    SALES_SUPPORT = "SALES_SUPPORT"
    SECURITY_FRAUD = "SECURITY_FRAUD"
    GENERAL_SUPPORT = "GENERAL_SUPPORT"


class Priority(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    URGENT = "URGENT"


class Sentiment(str, Enum):
    POSITIVE = "POSITIVE"
    NEUTRAL = "NEUTRAL"
    NEGATIVE = "NEGATIVE"