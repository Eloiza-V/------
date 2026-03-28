import enum


class UserRole(enum.Enum):
    USER = "user"
    MANAGER = "manager"
    ADMIN = "admin"
    PARTNER = "partner"
    MEDICAL_STAFF = "medical_staff"


class OrganizationType(enum.Enum):
    PHARMACY = "pharmacy"
    MED_CENTER = "med_center"
    HOSPITAL = "hospital"


class DosageUnitType(enum.Enum):
    MCG = "мкг"
    MG = "мг"
    G = "г"
    IU = "МЕ"
    UNITS = "ЕД"
    PERCENT = "%"


class VolumeUnitType(enum.Enum):
    G = "г"
    PIECES = "шт"
    DOSE = "доза"
    AMPOULE = "амп"
    VIAL = "флак"
    ML = "мл"
    DROPS = "капл"


class AvailabilityStatus(enum.Enum):
    IN_STOCK = "в_наличии"
    ON_ORDER = "под_заказ"
    OUT_OF_STOCK = "нет_в_наличии"


class FavoriteTargetType(enum.Enum):
    ORGANIZATION = "organization"
    DRUG = "drug"
    CART = "cart"
