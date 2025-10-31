from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import List, Optional
import uuid
from datetime import datetime, timezone


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")


# Define Models
class Masterclass(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    description: str
    instructor: str
    date: str  # ISO format date
    time: str
    duration: str
    image_url: Optional[str] = None
    recording_url: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class MasterclassCreate(BaseModel):
    title: str
    description: str
    instructor: str
    date: str
    time: str
    duration: str
    image_url: Optional[str] = None
    recording_url: Optional[str] = None

class MasterclassUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    instructor: Optional[str] = None
    date: Optional[str] = None
    time: Optional[str] = None
    duration: Optional[str] = None
    image_url: Optional[str] = None
    recording_url: Optional[str] = None

class Registration(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    email: EmailStr
    contact: str
    masterclass_id: str
    masterclass_title: str
    registered_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class RegistrationCreate(BaseModel):
    name: str
    email: EmailStr
    contact: str
    masterclass_id: str

# Public Endpoints
@api_router.get("/")
async def root():
    return {"message": "Masterclass API"}

@api_router.get("/masterclasses", response_model=List[Masterclass])
async def get_upcoming_masterclasses():
    """Get all upcoming masterclasses (future dates only)"""
    today = datetime.now(timezone.utc).date().isoformat()
    
    masterclasses = await db.masterclasses.find({}, {"_id": 0}).to_list(1000)
    
    # Filter upcoming masterclasses and convert datetime
    upcoming = []
    for mc in masterclasses:
        if isinstance(mc['created_at'], str):
            mc['created_at'] = datetime.fromisoformat(mc['created_at'])
        if mc['date'] >= today:
            upcoming.append(mc)
    
    # Sort by date
    upcoming.sort(key=lambda x: x['date'])
    return upcoming

@api_router.get("/masterclasses/past", response_model=List[Masterclass])
async def get_past_masterclasses():
    """Get all past masterclasses with recordings"""
    today = datetime.now(timezone.utc).date().isoformat()
    
    masterclasses = await db.masterclasses.find({}, {"_id": 0}).to_list(1000)
    
    # Filter past masterclasses with recordings
    past = []
    for mc in masterclasses:
        if isinstance(mc['created_at'], str):
            mc['created_at'] = datetime.fromisoformat(mc['created_at'])
        if mc['date'] < today and mc.get('recording_url'):
            past.append(mc)
    
    # Sort by date descending
    past.sort(key=lambda x: x['date'], reverse=True)
    return past

@api_router.post("/register", response_model=Registration)
async def register_for_masterclass(input: RegistrationCreate):
    """Register for a masterclass"""
    # Check if masterclass exists
    masterclass = await db.masterclasses.find_one({"id": input.masterclass_id}, {"_id": 0})
    if not masterclass:
        raise HTTPException(status_code=404, detail="Masterclass not found")
    
    # Check if already registered
    existing = await db.registrations.find_one({
        "email": input.email,
        "masterclass_id": input.masterclass_id
    })
    if existing:
        raise HTTPException(status_code=400, detail="Already registered for this masterclass")
    
    # Create registration
    registration_dict = input.model_dump()
    registration_dict['masterclass_title'] = masterclass['title']
    registration_obj = Registration(**registration_dict)
    
    doc = registration_obj.model_dump()
    doc['registered_at'] = doc['registered_at'].isoformat()
    
    await db.registrations.insert_one(doc)
    return registration_obj

# Admin Endpoints
@api_router.post("/admin/masterclass", response_model=Masterclass)
async def create_masterclass(input: MasterclassCreate):
    """Create a new masterclass"""
    masterclass_obj = Masterclass(**input.model_dump())
    
    doc = masterclass_obj.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    
    await db.masterclasses.insert_one(doc)
    return masterclass_obj

@api_router.get("/admin/masterclasses", response_model=List[Masterclass])
async def get_all_masterclasses():
    """Get all masterclasses (admin view)"""
    masterclasses = await db.masterclasses.find({}, {"_id": 0}).to_list(1000)
    
    for mc in masterclasses:
        if isinstance(mc['created_at'], str):
            mc['created_at'] = datetime.fromisoformat(mc['created_at'])
    
    # Sort by date descending
    masterclasses.sort(key=lambda x: x['date'], reverse=True)
    return masterclasses

@api_router.put("/admin/masterclass/{masterclass_id}", response_model=Masterclass)
async def update_masterclass(masterclass_id: str, input: MasterclassUpdate):
    """Update a masterclass"""
    # Get existing masterclass
    existing = await db.masterclasses.find_one({"id": masterclass_id}, {"_id": 0})
    if not existing:
        raise HTTPException(status_code=404, detail="Masterclass not found")
    
    # Update fields
    update_data = {k: v for k, v in input.model_dump().items() if v is not None}
    if update_data:
        await db.masterclasses.update_one({"id": masterclass_id}, {"$set": update_data})
    
    # Get updated masterclass
    updated = await db.masterclasses.find_one({"id": masterclass_id}, {"_id": 0})
    if isinstance(updated['created_at'], str):
        updated['created_at'] = datetime.fromisoformat(updated['created_at'])
    
    return Masterclass(**updated)

@api_router.delete("/admin/masterclass/{masterclass_id}")
async def delete_masterclass(masterclass_id: str):
    """Delete a masterclass"""
    result = await db.masterclasses.delete_one({"id": masterclass_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Masterclass not found")
    return {"message": "Masterclass deleted successfully"}

@api_router.get("/admin/registrations", response_model=List[Registration])
async def get_all_registrations():
    """Get all registrations"""
    registrations = await db.registrations.find({}, {"_id": 0}).to_list(1000)
    
    for reg in registrations:
        if isinstance(reg['registered_at'], str):
            reg['registered_at'] = datetime.fromisoformat(reg['registered_at'])
    
    registrations.sort(key=lambda x: x['registered_at'], reverse=True)
    return registrations

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()