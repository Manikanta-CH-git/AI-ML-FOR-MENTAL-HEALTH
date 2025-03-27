from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr, constr
from sqlalchemy import create_engine, Column, Integer, String, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
import joblib
import numpy as np

# Database Configuration
DATABASE_URL = "mysql+pymysql://root:@localhost/mental_health_db"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Database Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Feature List for Prediction
FEATURES = [
    "ag+1:629e", "feeling.nervous", "panic", "breathing.rapidly", "sweating",
    "trouble.in.concentration", "having.trouble.in.sleeping", "having.trouble.with.work",
    "hopelessness", "anger", "over.react", "change.in.eating", "suicidal.thought",
    "feeling.tired", "close.friend", "social.media.addiction", "weight.gain",
    "introvert", "popping.up.stressful.memory", "having.nightmares",
    "avoids.people.or.activities", "feeling.negative", "trouble.concentrating",
    "blamming.yourself", "hallucinations", "repetitive.behaviour",
    "seasonally", "increased.energy"
]

# Database Models
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), index=True)
    phone = Column(String(20), unique=True)
    age = Column(Integer)
    blood_group = Column(String(5))
    email = Column(String(100), unique=True)
    gender = Column(String(20))
    responses = Column(JSON)

Base.metadata.create_all(bind=engine)

# Pydantic Models for Request Validation
from pydantic import BaseModel, EmailStr, validator

class UserRegistration(BaseModel):
    name: str
    phone: str
    age: int
    blood_group: str
    email: EmailStr
    gender: str

    # Validator for phone field
    @validator("phone")
    def validate_phone(cls, v):
        if not v.isdigit():
            raise ValueError("Phone number must contain only digits")
        if len(v) != 10:
            raise ValueError("Phone number must be 10 digits long")
        return v


class QuestionnaireResponse(BaseModel):
    responses: dict

# FastAPI App
app = FastAPI()

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load Pre-trained ML Model
try:
    mental_health_model = joblib.load('best_mental_health_model.pkl')
    label_mappings = joblib.load('label_encoder_mappings.pkl')
    reverse_label_mappings = {v: k for k, v in label_mappings.items()}
except Exception as e:
    print(f"Error loading model: {e}")
    mental_health_model = None

@app.post("/register")
def register_user(user: UserRegistration, db: Session = Depends(get_db)):
    try:
        db_user = User(
            name=user.name,
            phone=user.phone,
            age=user.age,
            blood_group=user.blood_group,
            email=user.email,
            gender=user.gender
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return {"message": "User registered successfully", "user_id": db_user.id}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/predict")
def predict_mental_health(questionnaire: QuestionnaireResponse):
    if not mental_health_model:
        raise HTTPException(status_code=500, detail="ML model not loaded")

    try:
        # Ensure all features are present
        input_features = [questionnaire.responses.get(feature, 0) for feature in FEATURES]
        features = np.array(input_features).reshape(1, -1)

        # Make prediction
        prediction = mental_health_model.predict(features)
        prediction_proba = mental_health_model.predict_proba(features)

        disorder = reverse_label_mappings[prediction[0]]

        return {
            "prediction": disorder,
            "probability": float(prediction_proba[0][1])
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)