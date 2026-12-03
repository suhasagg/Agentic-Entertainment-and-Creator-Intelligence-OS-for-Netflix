from enum import Enum
from pydantic import BaseModel, Field, ConfigDict

class Mode(str, Enum):
    PERSONAL = "personalized"
    STUDIO = "studio"
    INTERACTIVE = "interactive"
    UNIVERSE = "universe"
    NOSTALGIA = "nostalgia"
    SHORTS = "shorts"
    DISCOVERY = "discovery"

class Brief(BaseModel):
    model_config = ConfigDict(extra="forbid")
    mode: Mode
    prompt: str = Field(min_length=5, max_length=2000)
    genres: list[str] = Field(default_factory=list, max_length=10)
    era: str = Field(default="original", max_length=80)
    universe: str = Field(default="original", max_length=80)
    duration: int = Field(default=30, ge=10, le=120)
    rights_attested: bool = False

class Scene(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    action: str = Field(min_length=1, max_length=1200)
    camera: str = Field(min_length=1, max_length=300)
    audio: str = Field(min_length=1, max_length=300)
    seconds: int = Field(ge=2, le=60)

class Plan(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    logline: str = Field(min_length=1, max_length=500)
    world_bible: str = Field(min_length=1, max_length=1500)
    scenes: list[Scene] = Field(min_length=2, max_length=8)
    choices: list[str] = Field(default_factory=list, max_length=4)
    sources: list[str] = Field(default_factory=list, max_length=20)

class Assessment(BaseModel):
    score: int = Field(ge=0, le=100)
    issues: list[str] = Field(default_factory=list, max_length=10)

class Review(BaseModel):
    revision: int = Field(ge=1)
    rights_confirmed: bool
    approve: bool

class Choice(BaseModel):
    revision: int = Field(ge=1)
    index: int = Field(ge=0, le=3)
