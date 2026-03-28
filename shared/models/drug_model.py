from uuid import uuid4
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from shared.database import db


class Drug(db.Model):
    __tablename__ = "drug"

    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    name = db.Column(db.String(255), nullable=False, index=True)
    active_substance = db.Column(db.String(255), nullable=True, index=True)
    requires_prescription = db.Column(db.Boolean, default=False, nullable=False)
    manufacturer = db.Column(db.String(255), nullable=True)
    country_of_origin = db.Column(db.String(100), nullable=True)

    pharm_action = db.Column(db.Text, nullable=True)
    indications = db.Column(db.Text, nullable=True)
    contraindications = db.Column(db.Text, nullable=True)
    dosage_administration = db.Column(db.Text, nullable=True)
    side_effects = db.Column(db.Text, nullable=True)
    overdose = db.Column(db.Text, nullable=True)
    interaction = db.Column(db.Text, nullable=True)
    special_instructions = db.Column(db.Text, nullable=True)
    pregnancy_lactation = db.Column(db.Text, nullable=True)
    storage_conditions = db.Column(db.String(255), nullable=True)
    expiration_date = db.Column(db.String(100), nullable=True)

    # object_name'ы файлов в MinIO; presigned URL отдаёт media-service
    photo_object_names = db.Column(ARRAY(db.String), nullable=True)

    forms = db.relationship(
        "DrugForm", back_populates="drug", lazy="dynamic", cascade="all, delete-orphan"
    )

    @property
    def has_instruction(self) -> bool:
        return any([
            self.pharm_action, self.indications, self.contraindications,
            self.dosage_administration, self.side_effects, self.overdose,
            self.interaction, self.special_instructions, self.pregnancy_lactation,
            self.storage_conditions, self.expiration_date,
        ])

    def add_photo(self, object_name: str) -> None:
        if self.photo_object_names is None:
            self.photo_object_names = []
        if object_name not in self.photo_object_names:
            self.photo_object_names = self.photo_object_names + [object_name]

    def remove_photo(self, object_name: str) -> None:
        if self.photo_object_names:
            self.photo_object_names = [n for n in self.photo_object_names if n != object_name]

    def __repr__(self) -> str:
        return f"<Drug {self.name}>"
