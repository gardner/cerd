from typing import List, Optional
from pydantic import BaseModel, Field

class Theme(BaseModel):
    name: str = Field(description="Name of the theme (e.g., 'Police Brutality', 'Indigenous Land Rights')")
    description: Optional[str] = Field(description="Brief explanation of how this theme appears in the text")

class Group(BaseModel):
    name: str = Field(description="Name of the affected group (e.g., 'Roma', 'African Descent', 'Migrants')")

class Harm(BaseModel):
    name: str = Field(description="Type of harm or domain (e.g., 'Housing', 'Employment', 'Hate Speech')")

class LawEvent(BaseModel):
    name: str = Field(description="Name of the law, bill, court case, or event")
    description: Optional[str] = Field(description="Brief description of the law/event and its relevance")
    type: str = Field(description="Type: 'Law', 'Bill', 'Court Case', 'Event', 'Policy'")
    sentiment: str = Field(description="Sentiment of the text towards this: 'Positive', 'Negative', 'Neutral'")

class Quote(BaseModel):
    text: str = Field(description="Verbatim quote from the text")
    relevance: str = Field(description="Why this quote is representative")

class DocumentAnalysis(BaseModel):
    summary: str = Field(description="A concise summary of the document's main points regarding racial discrimination")
    themes: List[Theme] = Field(default_factory=list, description="List of major themes identified")
    affected_groups: List[Group] = Field(default_factory=list, description="List of groups mentioned as victims or subjects")
    harms: List[Harm] = Field(default_factory=list, description="List of specific harms or domains of discrimination")
    laws_and_events: List[LawEvent] = Field(default_factory=list, description="Specific laws, policies, or events mentioned")
    representative_quotes: List[Quote] = Field(default_factory=list, description="3-5 representative quotes from the document")
    severity_score: int = Field(description="1-10 score indicating the severity of the allegations (1=minor, 10=severe/systemic violence)")
