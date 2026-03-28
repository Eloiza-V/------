from typing import Dict, List, Optional
from shared.models.enums import UserRole

# --- Права доступа для менеджера --------------------------------------

MANAGER_CAN_CREATE_PHARMACIES = "can_create_pharmacies"
MANAGER_CAN_EDIT_PHARMACIES = "can_edit_pharmacies"
MANAGER_CAN_DELETE_PHARMACIES = "can_delete_pharmacies"
MANAGER_CAN_CREATE_HOSPITALS = "can_create_hospitals"
MANAGER_CAN_EDIT_HOSPITALS = "can_edit_hospitals"
MANAGER_CAN_DELETE_HOSPITALS = "can_delete_hospitals"
MANAGER_CAN_CREATE_MEDICAL_CENTERS = "can_create_medical_centers"
MANAGER_CAN_EDIT_MEDICAL_CENTERS = "can_edit_medical_centers"
MANAGER_CAN_DELETE_MEDICAL_CENTERS = "can_delete_medical_centers"
MANAGER_CAN_UPLOAD_PRICELISTS = "can_upload_pricelists"
MANAGER_CAN_EDIT_PRICELISTS = "can_edit_pricelists"
MANAGER_CAN_ADD_DRUGS = "can_add_drugs"
MANAGER_CAN_EDIT_DRUGS = "can_edit_drugs"
MANAGER_CAN_DELETE_DRUGS = "can_delete_drugs"
MANAGER_CAN_CREATE_DRUG_FORMS = "can_create_drug_forms"
MANAGER_CAN_EDIT_DRUG_FORMS = "can_edit_drug_forms"
MANAGER_CAN_DELETE_DRUG_FORMS = "can_delete_drug_forms"
MANAGER_CAN_EDIT_ARTICLES = "can_edit_articles"
MANAGER_CAN_DELETE_ARTICLES = "can_delete_articles"
MANAGER_CAN_CREATE_EMPLOYEE_CARDS = "can_create_employee_cards"
MANAGER_CAN_EDIT_EMPLOYEE_CARDS = "can_edit_employee_cards"
MANAGER_CAN_DELETE_EMPLOYEE_CARDS = "can_delete_employee_cards"


MANAGER_PERMISSIONS = [
    MANAGER_CAN_CREATE_PHARMACIES, MANAGER_CAN_EDIT_PHARMACIES, MANAGER_CAN_DELETE_PHARMACIES,
    MANAGER_CAN_CREATE_HOSPITALS, MANAGER_CAN_EDIT_HOSPITALS, MANAGER_CAN_DELETE_HOSPITALS,
    MANAGER_CAN_CREATE_MEDICAL_CENTERS, MANAGER_CAN_EDIT_MEDICAL_CENTERS, MANAGER_CAN_DELETE_MEDICAL_CENTERS,
    MANAGER_CAN_UPLOAD_PRICELISTS, MANAGER_CAN_EDIT_PRICELISTS,
    MANAGER_CAN_ADD_DRUGS, MANAGER_CAN_EDIT_DRUGS, MANAGER_CAN_DELETE_DRUGS,
    MANAGER_CAN_CREATE_DRUG_FORMS, MANAGER_CAN_EDIT_DRUG_FORMS, MANAGER_CAN_DELETE_DRUG_FORMS,
    MANAGER_CAN_EDIT_ARTICLES, MANAGER_CAN_DELETE_ARTICLES,
    MANAGER_CAN_CREATE_EMPLOYEE_CARDS, MANAGER_CAN_EDIT_EMPLOYEE_CARDS, MANAGER_CAN_DELETE_EMPLOYEE_CARDS,
]

# --- Права доступа для партнера --------------------------------------

PARTNER_CAN_EDIT_PHARMACIES = "can_edit_pharmacies"
PARTNER_CAN_DELETE_PHARMACIES = "can_delete_pharmacies"
PARTNER_CAN_EDIT_HOSPITALS = "can_edit_hospitals"
PARTNER_CAN_DELETE_HOSPITALS = "can_delete_hospitals"
PARTNER_CAN_EDIT_MEDICAL_CENTERS = "can_edit_medical_centers"
PARTNER_CAN_DELETE_MEDICAL_CENTERS = "can_delete_medical_centers"
PARTNER_CAN_UPLOAD_PRICELISTS = "can_upload_pricelists"
PARTNER_CAN_EDIT_PRICELISTS = "can_edit_pricelists"
PARTNER_CAN_CREATE_EMPLOYEE_CARDS = "can_create_employee_cards"
PARTNER_CAN_EDIT_EMPLOYEE_CARDS = "can_edit_employee_cards"
PARTNER_CAN_DELETE_EMPLOYEE_CARDS = "can_delete_employee_cards"


PARTNER_PERMISSIONS = [
    PARTNER_CAN_EDIT_PHARMACIES, PARTNER_CAN_DELETE_PHARMACIES,
    PARTNER_CAN_EDIT_HOSPITALS, PARTNER_CAN_DELETE_HOSPITALS,
    PARTNER_CAN_EDIT_MEDICAL_CENTERS, PARTNER_CAN_DELETE_MEDICAL_CENTERS,
    PARTNER_CAN_UPLOAD_PRICELISTS, PARTNER_CAN_EDIT_PRICELISTS,
    PARTNER_CAN_CREATE_EMPLOYEE_CARDS, PARTNER_CAN_EDIT_EMPLOYEE_CARDS, PARTNER_CAN_DELETE_EMPLOYEE_CARDS,
]

# --- Права доступа для медицинского персонала -------------------------

MEDICAL_STAFF_CAN_WRITE_ARTICLES = "can_write_articles"
MEDICAL_STAFF_CAN_EDIT_ARTICLES = "can_edit_articles"
MEDICAL_STAFF_CAN_DELETE_ARTICLES = "can_delete_articles"


MEDICAL_STAFF_PERMISSIONS = [
    MEDICAL_STAFF_CAN_WRITE_ARTICLES,
    MEDICAL_STAFF_CAN_EDIT_ARTICLES,
    MEDICAL_STAFF_CAN_DELETE_ARTICLES,
]

# --- Человекочитаемые названия прав доступа ---------------------------

PERMISSION_DISPLAY_NAMES = {
    MANAGER_CAN_CREATE_PHARMACIES: "Создание аптек",
    MANAGER_CAN_EDIT_PHARMACIES: "Редактирование аптек",
    MANAGER_CAN_DELETE_PHARMACIES: "Удаление аптек",

    MANAGER_CAN_CREATE_HOSPITALS: "Создание больниц",
    MANAGER_CAN_EDIT_HOSPITALS: "Редактирование больниц",
    MANAGER_CAN_DELETE_HOSPITALS: "Удаление больниц",

    MANAGER_CAN_CREATE_MEDICAL_CENTERS: "Создание медицинских центров",
    MANAGER_CAN_EDIT_MEDICAL_CENTERS: "Редактирование медицинских центров",
    MANAGER_CAN_DELETE_MEDICAL_CENTERS: "Удаление медицинских центров",

    MANAGER_CAN_UPLOAD_PRICELISTS: "Загрузка прайс-листов",
    MANAGER_CAN_EDIT_PRICELISTS: "Редактирование прайс-листов",

    MANAGER_CAN_ADD_DRUGS: "Добавление препаратов",
    MANAGER_CAN_EDIT_DRUGS: "Редактирование препаратов",
    MANAGER_CAN_DELETE_DRUGS: "Удаление препаратов",

    MANAGER_CAN_CREATE_DRUG_FORMS: "Создание форм препаратов",
    MANAGER_CAN_EDIT_DRUG_FORMS: "Редактирование форм препаратов",
    MANAGER_CAN_DELETE_DRUG_FORMS: "Удаление форм препаратов",

    MANAGER_CAN_EDIT_ARTICLES: "Редактирование статей",
    MANAGER_CAN_DELETE_ARTICLES: "Удаление статей",

    MANAGER_CAN_CREATE_EMPLOYEE_CARDS: "Создание карточек сотрудников",
    MANAGER_CAN_EDIT_EMPLOYEE_CARDS: "Редактирование карточек сотрудников",
    MANAGER_CAN_DELETE_EMPLOYEE_CARDS: "Удаление карточек сотрудников",

    PARTNER_CAN_UPLOAD_PRICELISTS: "Загрузка прайс-листов",
    PARTNER_CAN_EDIT_PRICELISTS: "Редактирование прайс-листов",

    PARTNER_CAN_CREATE_EMPLOYEE_CARDS: "Создание карточек сотрудников",
    PARTNER_CAN_EDIT_EMPLOYEE_CARDS: "Редактирование карточек сотрудников",
    PARTNER_CAN_DELETE_EMPLOYEE_CARDS: "Удаление карточек сотрудников",
    
    MEDICAL_STAFF_CAN_WRITE_ARTICLES: "Написание статей",
    MEDICAL_STAFF_CAN_EDIT_ARTICLES: "Редактирование статей",
    MEDICAL_STAFF_CAN_DELETE_ARTICLES: "Удаление статей",
}

# --- Функции для работы с правами доступа -----------------------------

def get_all_permissions_for_role(role: UserRole) -> List[str]:
    return {
        UserRole.MANAGER: MANAGER_PERMISSIONS,
        UserRole.PARTNER: PARTNER_PERMISSIONS,
        UserRole.MEDICAL_STAFF: MEDICAL_STAFF_PERMISSIONS,
    }.get(role, [])


def get_default_permissions_for_role(role: UserRole) -> Dict[str, bool]:
    return {perm: False for perm in get_all_permissions_for_role(role)}


def validate_permissions(permissions: Dict[str, bool], role: UserRole) -> tuple[bool, str]:
    valid = set(get_all_permissions_for_role(role))
    if not valid:
        return (False, "Для данной роли нет управляемых прав") if permissions else (True, "")
    for key in permissions:
        if key not in valid:
            return False, f"Недопустимое право: {key}"
    return True, ""


def get_permission_display_name(permission: str, role: Optional[UserRole] = None) -> str:
    return PERMISSION_DISPLAY_NAMES.get(permission, permission)
