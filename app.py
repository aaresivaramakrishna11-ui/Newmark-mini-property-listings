from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, PositiveFloat
from typing import List, Dict, Any, Optional
import os
import json

DATA_FILE = os.path.join(os.path.dirname(__file__), "data.json")

# --------- Models ---------
class ListingIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    price: PositiveFloat
    location: str = Field(min_length=1, max_length=120)
    description: str = Field(min_length=1, max_length=5000)

class Listing(ListingIn):
    id: int

class SummaryRequest(BaseModel):
    # Placeholder for expansion (e.g., tone/style)
    prompt: Optional[str] = None

class SummaryResponse(BaseModel):
    bullets: List[str]

# --------- Storage helpers ---------
def _load_store() -> Dict[str, Any]:
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump({"listings": []}, f)
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def _save_store(store: Dict[str, Any]) -> None:
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(store, f, indent=2)

def _next_id(listings: List[Dict[str, Any]]) -> int:
    return (max((l["id"] for l in listings), default=0) + 1)

# --------- App ---------
app = FastAPI(title="Newmark Mini Property Listings", version="1.0.0")

# CORS for local dev (React default ports 5173/5174)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:5174", "http://127.0.0.1:5174"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/listings", response_model=List[Listing])
def get_listings() -> List[Listing]:
    store = _load_store()
    return [Listing(**l) for l in store.get("listings", [])]

@app.post("/listings", response_model=Listing, status_code=201)
def add_listing(payload: ListingIn) -> Listing:
    store = _load_store()
    listings = store.get("listings", [])
    listing = Listing(id=_next_id(listings), **payload.model_dump())
    listings.append(listing.model_dump())
    store["listings"] = listings
    _save_store(store)
    return listing

@app.get("/listings/{listing_id}", response_model=Listing)
def get_listing(listing_id: int) -> Listing:
    store = _load_store()
    for l in store.get("listings", []):
        if l["id"] == listing_id:
            return Listing(**l)
    raise HTTPException(status_code=404, detail="Listing not found")

def naive_summarize(title: str, price: float, location: str, description: str) -> List[str]:
    # Extremely simple "AI-ish" summary without calling external APIs
    # Keep bullets short and user-friendly for demo
    desc = description.strip().splitlines()[0]
    first_sentence = desc.split(".")[0][:120]
    bullets = [
        f"{title} in {location} priced at ${price:,.0f}.",
        f"Highlights: {first_sentence.strip()}".rstrip(".") + ".",
        "Ideal for buyers seeking value, location, and clear essentials.",
    ]
    return bullets

@app.post("/listings/{listing_id}/summary", response_model=SummaryResponse)
def summarize_listing(listing_id: int, req: SummaryRequest = None) -> SummaryResponse:
    store = _load_store()
    for l in store.get("listings", []):
        if l["id"] == listing_id:
            bullets = naive_summarize(l["title"], l["price"], l["location"], l["description"])
            return SummaryResponse(bullets=bullets)
    raise HTTPException(status_code=404, detail="Listing not found")
