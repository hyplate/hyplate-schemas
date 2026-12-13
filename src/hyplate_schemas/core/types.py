import re
from enum import Enum

TAGS: dict = {
    "article": "art",
    "podcast": "pod",
    "file": "fil",
    "source": "sou",
    "transcript": "tra",
    "summary": "sum",
    "entity": "ent",
    "job": "job",
    "audio": "aud",
    "video": "vid",
    "image": "img",
    "document": "doc",
    "text": "txt",
    "category": "cat",
}


class BaseEnum(Enum):
    """Enum with helpers for listing members and building id tags."""

    @classmethod
    def choices(cls, **kwargs) -> list[str]:
        """Return every member's value, ignoring ``kwargs``."""
        return [member.value for member in cls]

    def tag(self, tag: str | None = None) -> str:
        """Return the short tag used in ids.

        ``tag`` wins when given. Otherwise the value's entry in ``TAGS``, falling
        back to the first three characters of the value, in lowercase.
        """
        return tag or TAGS.get(self.value, self.value[0:3].lower())


class ItemType(BaseEnum):
    """Kinds of item the package models."""

    ARTICLE = TAGS.get("article")
    PODCAST = TAGS.get("podcast")
    FILE = TAGS.get("file")
    SOURCE = TAGS.get("source")
    TRANSCRIPT = TAGS.get("transcript")
    SUMMARY = TAGS.get("summary")
    ENTITY = TAGS.get("entity")
    JOB = TAGS.get("job")
    CATEGORY = TAGS.get("category")


class FileType(BaseEnum):
    """Kinds of file an item can hold."""

    AUDIO = TAGS.get("audio")
    VIDEO = TAGS.get("video")
    IMAGE = TAGS.get("image")
    DOCUMENT = TAGS.get("document")
    TEXT = TAGS.get("text")


class AudioExtension(BaseEnum):
    """Supported audio file extensions."""

    MP3 = "mp3"
    WAV = "wav"
    AAC = "aac"
    M4A = "m4a"
    OGG = "ogg"
    FLAC = "flac"
    WMA = "wma"


class VideoExtension(BaseEnum):
    """Supported video file extensions and sources."""

    MP4 = "mp4"
    AVI = "avi"
    MOV = "mov"
    WMV = "wmv"
    FLV = "flv"
    WEBM = "webm"
    MKV = "mkv"
    YOUTUBE = "youtube"


class ImageExtension(BaseEnum):
    """Supported image file extensions."""

    JPEG = "jpeg"
    JPG = "jpg"
    PNG = "png"
    GIF = "gif"
    BMP = "bmp"
    TIFF = "tiff"
    WEBP = "webp"
    SVG = "svg"
    ICO = "ico"


class DocumentExtension(BaseEnum):
    """Supported document file extensions."""

    PDF = "pdf"
    DOCX = "docx"
    XLSX = "xlsx"
    PPTX = "pptx"
    CSV = "csv"


class SupportedLanguage(BaseEnum):
    """Supported languages, as ISO 639-1 codes."""

    ENGLISH = "en"
    FRENCH = "fr"
    CHINESE = "zh"
    JAPANESE = "ja"
    GERMAN = "de"
    SPANISH = "es"
    ITALIAN = "it"


class SupportedCountry(BaseEnum):
    """Supported countries and regions, as two-letter codes."""

    AUSTRALIA = "au"
    UNITED_STATES = "us"
    UNITED_KINGDOM = "gb"
    EUROPE = "eu"
    ITALY = "it"
    CANADA = "ca"
    CHINA = "cn"
    JAPAN = "jp"
    QATAR = "qa"


class CDNType(BaseEnum):
    """Supported CDN providers."""

    AWS = "aws"
    DOSP = "dosp"


class EntityType(BaseEnum):
    """Named entity types, using spaCy's label names."""

    PERSON = "PERSON"
    ORGANIZATION = "ORG"
    LOCALITY = "GPE"
    LOCATION = "LOC"
    EVENT = "EVENT"
    LAW = "LAW"
    NORP = "NORP"
    WORK_OF_ART = "WORK_OF_ART"
    PRODUCT = "PRODUCT"
    DATE = "DATE"
    TIME = "TIME"
    PERCENT = "PERCENT"
    MONEY = "MONEY"
    ORDINAL = "ORDINAL"
    CARDINAL = "CARDINAL"


class SourceCategory(BaseEnum):
    """Kinds of content publisher."""

    GOVERNMENT = "government"
    NEWS_AGENCY = "news agency"


class MimeType(BaseEnum):
    """Broad content types, each matched by the keywords in its value."""

    XML = "xml"
    JSON = "json"
    AUDIO = "audio"
    VIDEO = "video"
    IMAGE = "image"
    DOCUMENT = "pdf,csv,docx,xls"
    HTML = "html"

    @classmethod
    def from_mime_type(cls, mime_type: str) -> "MimeType":
        """Return the first member with a keyword in ``mime_type``.

        Members are checked in definition order, ignoring case, except ``XML``,
        which is checked last so that types such as ``image/svg+xml`` keep their
        main type. ``HTML`` is the fallback when nothing matches.
        """
        mime_type = str(mime_type).lower()
        for member in sorted(cls, key=lambda member: member is cls.XML):
            if any(keyword in mime_type for keyword in member.value.split(",")):
                return member
        return cls.HTML


class JobType(BaseEnum):
    """Kinds of processing job."""

    EXTRACTION = "extraction"
    NLP = "nlp"
    METRICS = "metrics"
    SUMMARIZATION = "summarization"
    NER = "ner"
    EMBEDDING = "embedding"
    TRANSCRIPTION = "transcription"


class NewsCategory(BaseEnum):
    """Categories for the newsbot."""

    POLITICS = "politics"
    ECONOMY = "economy"
    MONEY = "money"
    SCIENCE = "science"
    TECHNOLOGY = "technology"
    ENTERTAINMENT = "entertainment"
    SPORTS = "sports"
    CLIMATE = "climate"
    HEALTH = "health"
    EDUCATION = "education"
    ENVIRONMENT = "environment"
    CRIME = "crime"
    TRAVEL = "travel"
    FOOD = "food"
    FASHION = "fashion"
    WAR = "war"
    INVESTIGATION = "investigation"
    FACTCHECK = "factcheck"
    OPINION = "opinion"
    REVIEW = "review"
    ANALYSIS = "analysis"
    FEATURE = "feature"
    INTERVIEW = "interview"
    AI = "ai"
    NEWS = "news"
    FILM = "film"
    LIFESTYLE = "lifestyle"
    CULTURE = "culture"

    @classmethod
    def mapper(cls) -> dict["NewsCategory", list[str]]:
        """Return the keywords that identify each category."""
        return {
            cls.POLITICS: [
                "politic",
                "government",
                "election",
            ],
            cls.ECONOMY: [
                "economy",
                "finance",
                "market",
                "stock",
                "currency",
                "business",
                "investment",
                "economy",
                "tax",
            ],
            cls.MONEY: [
                "money",
                "finance",
                "market",
                "stock",
                "currency",
                "business",
                "investment",
                "economy",
                "tax",
            ],
            cls.SCIENCE: [
                "science",
                "tech",
                "research",
                "innovation",
                "science",
            ],
            cls.TECHNOLOGY: ["tech", "innovation", "artificial intelligence"],
            cls.AI: [
                "artificial intelligence",
            ],
            cls.ENTERTAINMENT: [
                "entertainment",
                "music",
                "movie",
                "tv",
                "radio",
                "showbiz",
            ],
            cls.SPORTS: [
                "sport",
                "football",
                "basketball",
                "baseball",
                "hockey",
                "soccer",
            ],
            cls.CLIMATE: ["climate", "environment"],
            cls.HEALTH: [
                "health",
                "medicine",
                "health",
            ],
            cls.EDUCATION: [
                "education",
                "school",
            ],
            cls.ENVIRONMENT: [
                "environment",
            ],
            cls.CRIME: [
                "crime",
                "crime",
            ],
            cls.TRAVEL: [
                "travel",
                "travel",
            ],
            cls.FOOD: [
                "food",
                "food",
            ],
            cls.FASHION: [
                "fashion",
                "fashion",
            ],
            cls.WAR: [
                "war",
                "military",
                "conflict",
                "defence",
                "army",
                "navy",
                "airforce",
                "arm forces",
            ],
            cls.INVESTIGATION: [
                "investigat",
            ],
            cls.FACTCHECK: [
                "factcheck",
                "fact-check",
            ],
            cls.OPINION: [
                "opinion",
                "comment",
            ],
            cls.REVIEW: ["review"],
            cls.ANALYSIS: [
                "analysis",
            ],
            cls.FEATURE: [
                "feature",
            ],
            cls.INTERVIEW: [
                "interview",
                "conversation",
                "fire side chat",
                "fireside chat",
            ],
            cls.FILM: [
                "film",
            ],
            cls.LIFESTYLE: [
                "lifestyle",
                "life style",
                "culture",
                "fashion",
                "food",
                "travel",
            ],
            cls.CULTURE: [
                "culture",
                "music",
                "literature",
                "theater",
                "dance",
                "film",
                "photography",
                "heritage",
                "lifestyle",
            ],
        }

    @classmethod
    def map_category(cls, v: str) -> list["NewsCategory"]:
        """Return every category with a keyword found in ``v``, in mapper order."""
        return [
            category
            for category, keywords in cls.mapper().items()
            if any(
                re.search(rf"\b{re.escape(keyword)}", str(v), re.IGNORECASE)
                for keyword in keywords
            )
        ]
