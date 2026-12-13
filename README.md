# hyplate-schemas

Shared [Pydantic](https://docs.pydantic.dev) v2 schemas for Hyplate services: the common data language for records that cross ingestion, knowledge, intelligence, measurement and API boundaries.

Every Hyplate service that produces or consumes an article, file, source or entity imports its models from this package. That keeps IDs, field names, enums and serialisation the same across the pipeline, so services don't each write their own incompatible copies.

| | |
| --- | --- |
| Install name | `hyplate-schemas` |
| Import name | `hyplate_schemas` |
| Version | `0.1.0` (early development; the API can still change) |
| Python | 3.12 or later |
| Distribution | Library, installed from Git |
| Owner | Hyplate Database (see [ROLE.md](ROLE.md)) |
| Visibility | Private |

This code was lifted and shifted from the legacy `hypschemas` repository (commit `5fb6809`) and renamed. Apart from the name and import paths, the only change is one lint fix. The repository's longer-term plan is in [docs/REPOSITORY_PLAN.md](docs/REPOSITORY_PLAN.md); rules for agents working here are in [AGENTS.md](AGENTS.md).

## What it owns, and what it doesn't

This package owns **record definitions and validation**: field names, types, enums, deterministic IDs and serialisation. It does not own database access, crawling, model inference or HTTP routing. Those belong to the services that import it.

A few helpers do reach outside the process, and you should know about them: `BaseUrl` can send a `HEAD` request, and file schemas can download their content. Neither happens on import or validation; only when you access the relevant property. See [URLs](#urls) and [Files](#files).

## Status

| Module | Contents | State |
| --- | --- | --- |
| `hyplate_schemas.core` | Base classes, `ItemSchema`, `BaseUrl`, enums, settings, helpers | Working, tested |
| `hyplate_schemas.lib.article` | `ArticleSchema` and its meta, content, NLP and metrics sections | Working, tested; `to_dynamo()` has a known bug |
| `hyplate_schemas.lib.file` | `AudioFile`, `VideoFile`, `ImageFile`, `DocumentFile` | Working, tested |
| `hyplate_schemas.lib.source` | `BaseSource`, `Locale` | Working, tested; `Locale.map_locale` is a placeholder |
| `hyplate_schemas.lib.entity` | `BaseEntitySchema`, `PersonEntity`, `OrganizationEntity` | Working, tested |
| `lib.entity` `event`, `gpe`, `lang`, `law`, `loc` | — | Empty files |
| `lib.podcast`, `lib.transcript`, `lib.job` | — | Empty placeholders |

**Planned, not built:** generated JSON Schema and TypeScript types on release, shared test fixtures, contract migration notes, and records for stories, spans, provenance and service events. See [docs/REPOSITORY_PLAN.md](docs/REPOSITORY_PLAN.md).

## Setup

Requirements: Python 3.12+ and [uv](https://docs.astral.sh/uv/).

To work on the package:

```sh
git clone https://github.com/hyplate/hyplate-schemas.git
cd hyplate-schemas
uv sync
```

To use it from another service (the repository is private, so you need read access):

```sh
uv add git+https://github.com/hyplate/hyplate-schemas.git
```

Most public names are re-exported from the top-level package, so `from hyplate_schemas import ArticleSchema, BaseUrl` works. The entity schemas are the exception (see [Entities](#entities)).

## Usage

### Define a schema

Subclass `BaseSchema` for any model.

```python
from pydantic import Field
from hyplate_schemas.core import BaseSchema


class Note(BaseSchema):
    note_text: str = Field(..., examples=["hello"])
    note_score: float = 0.123456


note = Note(note_text="hi")

note.to_dict()  # {'note_text': 'hi', 'note_score': 0.1235}
note.model_dump()  # {'note_text': 'hi', 'note_score': 0.123456}
```

`to_dict()` returns JSON-safe output. In that output, and in `model_dump_json()`:

- floats are rounded to four decimal places, including floats inside lists, dictionaries and nested schemas;
- URLs are strings;
- enums are their values.

Plain `model_dump()` keeps full precision.

Enum fields always hold the enum's value, not the enum member. A field typed `SupportedLanguage` reads back as `"en"`, whether it was set from `"en"`, from `SupportedLanguage.ENGLISH`, or by default.

### Generate mock data

Every schema can build a fake instance of itself with [polyfactory](https://polyfactory.litestar.dev). Values come from each field's `examples` where they are set, and are random otherwise. Keyword arguments override individual fields.

```python
Note.mock_me()  # Note(note_text='hello', note_score=<random float>)
Note.mock_me(note_text="custom")  # Note(note_text='custom', ...)
```

Mock data never makes a network request.

### Define an item

Subclass `ItemSchema` for a top-level item that is stored and tracked, such as an article or a podcast. Each subclass must set `__item_type__`; a subclass without one raises `ValueError` when it is defined.

In return the subclass gets these fields:

| Field | Required | Notes |
| --- | --- | --- |
| `meta_url` | yes | `BaseUrl` |
| `meta_canonical` | yes | `BaseUrl`; the ID is built from this |
| `meta_title` | yes | |
| `meta_published` | yes | UTC Unix timestamp |
| `meta_language` | no | Defaults to `en` |
| `meta_id` | computed | Item type's three-letter tag, `_`, then a hash of the canonical URL |
| `item_type` | computed | The subclass's `__item_type__` |
| `collection` | computed | Storage collection name, the item type's value |

```python
from typing import ClassVar
from hyplate_schemas.core import ItemSchema, ItemType


class Podcast(ItemSchema):
    __item_type__: ClassVar[ItemType] = ItemType.PODCAST


episode = Podcast(
    meta_url="http://www.example.com/ep/1",
    meta_canonical="http://www.example.com/ep/1",
    meta_title="Episode 1",
    meta_published=1714732800.0,
)

episode.meta_id  # 'pod_58439e65f259b562'
episode.collection  # 'podcast'
str(episode.meta_url)  # 'https://example.com/ep/1'
```

The same canonical URL always gives the same `meta_id`, on any machine.

Item subclasses register themselves by type, so a service can look up the right schema for an `ItemType`:

```python
ItemSchema.__schema_registry__[ItemType.PODCAST]  # Podcast
```

### URLs

`BaseUrl` normalises the start of every URL: the scheme becomes `https://` and a leading `www.` is dropped. The path and query string are left as they are.

```python
from hyplate_schemas.core import BaseUrl

url = BaseUrl("http://www.example.com/a")

str(url)  # 'https://example.com/a'
url.host  # 'example.com'
url == BaseUrl("https://example.com/a")  # True
```

Two URLs that normalise to the same string are equal and hash alike, so they dedupe in sets and dictionary keys. A `BaseUrl` is never equal to a plain string; compare with `str(url)`.

`BaseUrl` can also check the URL over the network. These properties send one `HEAD` request on first access and cache the result on that `BaseUrl` object.

| Property | Returns |
| --- | --- |
| `response` | The response, or `None` if the request failed |
| `status_code` | HTTP status, or `None` if the request failed |
| `is_live` | `True` when the status is below 400, otherwise `False` |
| `mime_type` | A `MimeType` taken from the `Content-Type` header, or `None` if the URL is not live |

Requests impersonate a browser through [curl_cffi](https://github.com/lexiforest/curl_cffi) and time out after 60 seconds. A failed request never raises; it gives `None` or `False`.

### Files

`hyplate_schemas.lib.file` has one class per file type. Each accepts only its own extensions.

| Class | Extensions |
| --- | --- |
| `AudioFile` | `mp3`, `wav`, `aac`, `m4a`, `ogg`, `flac`, `wma` |
| `VideoFile` | `mp4`, `avi`, `mov`, `wmv`, `flv`, `webm`, `mkv`, `youtube` |
| `ImageFile` | `jpeg`, `jpg`, `png`, `gif`, `bmp`, `tiff`, `webp`, `svg`, `ico` |
| `DocumentFile` | `pdf`, `docx`, `xlsx`, `pptx`, `csv` |

A file needs an extension and at least one of `file_url` or `file_path`.

```python
from hyplate_schemas.lib.file import AudioFile

clip = AudioFile(file_url="https://www.example.com/clip.mp3", file_ext="mp3")

clip.to_dict()
# {'file_ref_id': None,
#  'file_url': 'https://example.com/clip.mp3',
#  'file_title': None,
#  'file_ext': 'mp3',
#  'file_path': None,
#  'file_type': 'audio',
#  'file_id': 'file_d30a692331633370'}
```

`file_id` is a hash of the URL, or of the path when there is no URL. `file_type` is set by the class. `file_ref_id` points back to the item the file came from, such as an article's `meta_id`.

The fields also accept the `meta_` names used by scraped data: `meta_url` or `meta_canonical` for `file_url`, `meta_title` for `file_title`, and `meta_ext` for `file_ext`.

| Member | Behaviour |
| --- | --- |
| `is_valid()` | `True` when every location given exists: the path exists, and the URL (if any) is live. |
| `file_stream` | The file's bytes as a `BytesIO`. Reads the local path if it exists; otherwise downloads the URL. `None` if neither works. Cached after the first read. |
| `embed()` | All file types. Raises `NotImplementedError`. |
| `summarize()`, `translate()` | Audio, video and documents. Raise `NotImplementedError`. |
| `transcribe()` | Audio and video. Raises `NotImplementedError`. |

The processing methods are hooks: services subclass a file class and implement them. This package does no inference.

### Articles

`ArticleSchema` is an item made of four sections.

| Section | Schema | Field prefix | Holds |
| --- | --- | --- | --- |
| `meta` | `ArticleMetaSchema` | `meta_` | Source, URLs, title, headline, description, dates, categories, authors, feeds |
| `content` | `ArticleContentSchema` | `cont_` | Body text, lead paragraph, attached files, references, outer HTML |
| `nlp` | `ArticleNlpSchema` | `nlp_` | Word and sentence counts, sentiment, keywords, entities, emotions, summary |
| `metrics` | `ArticleMetricsSchema` | `met_` | Read time, readability, Flesch–Kincaid, manipulation, click-bait, coherence and other scores |

It accepts the sections in three forms:

```python
from hyplate_schemas.lib.article import ArticleSchema

# 1. One flat dictionary. Keys are sorted into sections by prefix.
article = ArticleSchema(
    **{
        "meta_url": "https://example.com/a",
        "meta_canonical": "https://example.com/a",
        "meta_title": "A title",
        "meta_published": 1714732800.0,
        "meta_src": "Example News",
        # ... the remaining meta_ fields
        "cont_content": "...",
        # ... the cont_, nlp_ and met_ fields
    }
)

# 2. Nested dictionaries.
article = ArticleSchema(meta={...}, content={...}, nlp={...}, metrics={...})

# 3. Schema instances.
article = ArticleSchema(
    meta=ArticleMetaSchema(...),
    content=ArticleContentSchema(...),
    nlp=ArticleNlpSchema(...),
    metrics=ArticleMetricsSchema(...),
)
```

The top-level item fields (`meta_url`, `meta_canonical`, `meta_title`, `meta_published`, `meta_language`) are filled from the `meta` section when they are not given directly. A section passed explicitly takes priority over flat keys with the same prefix. The input dictionary is never modified.

The output of `to_dict()` is always the nested form, and it can be passed straight back to `ArticleSchema(**data)`.

| Member | Behaviour |
| --- | --- |
| `is_valid()` | `True` when the content has more than 20 words, or the article has at least one audio or video file. |
| `to_dynamo()` | A DynamoDB-ready dictionary: files and outer HTML moved to top-level keys, `meta_published` as a `YYYYMMDD` integer, a `content_key` of `locale::source::language::meta_id`, and floats as `Decimal`. See [Known issues](#known-issues). |

### Sources

`BaseSource` describes a publisher or media source: `src_name`, `src_sitename`, `src_website` and `src_type` (an `ItemType`, default `article`), plus an optional list of Wikipedia links in `src_wikis`. Its `src_locale` is a `Locale`: country, language and optional city, state, postal code and street.

```python
from hyplate_schemas.lib.source import BaseSource

source = BaseSource(
    src_name="Example News",
    src_sitename="Example News",
    src_website="https://www.example.com",
)
source.src_locale.country  # 'us'
```

`Locale.map_locale(address)` is a placeholder. It ignores the address and returns a mock locale.

### Entities

`BaseEntitySchema` describes a named entity. Every entity needs `ent_id`, `ent_text`, `ent_wiki_id` (a Wikidata ID such as `Q42`), `ent_type`, `ent_label`, `ent_subtype` and `ent_instance`. `meta_id` is `ent_` followed by a hash of `ent_wiki_id`, so the same Wikidata entity always gets the same ID.

`PersonEntity` adds names, gender, dates and place of birth and death, country, education and occupation. `OrganizationEntity` adds name, type, founding year, headquarters, founders, parents and children. Both default `ent_type` and `ent_label`.

The two subclasses are not exported from `hyplate_schemas.lib.entity` or the top-level package yet. Import them from their modules:

```python
from hyplate_schemas.lib.entity import BaseEntitySchema, EntityFieldID
from hyplate_schemas.lib.entity.person import PersonEntity
from hyplate_schemas.lib.entity.org import OrganizationEntity
```

`EntityFieldID` (just `ent_text` and an optional `ent_wiki_id`) is the lightweight reference used wherever one record points to an entity, such as an organisation's founders or an article's NLP entities.

### Enums

`hyplate_schemas.core` exports the enums shared across services:

| Enum | Members |
| --- | --- |
| `ItemType` | article, podcast, file, source, transcript, summary, entity, job |
| `FileType` | audio, video, image, document, text |
| `EntityType` | spaCy-style labels: `PERSON`, `ORG`, `GPE`, `LOC`, `EVENT`, `LAW`, `NORP`, and others |
| `JobType` | extraction, nlp, metrics, summarization, ner, embedding, transcription |
| `NewsCategory` | 28 categories, from politics and economy to factcheck and ai |
| `SourceCategory` | government, news agency |
| `SupportedLanguage` | en, fr, zh, ja, de, es, it |
| `SupportedCountry` | au, us, gb, eu, it, ca, cn, jp, qa |
| `MimeType` | xml, json, audio, video, image, document, html |
| `CDNType` | aws, dosp |
| `AudioExtension`, `VideoExtension`, `ImageExtension`, `DocumentExtension` | See [Files](#files) |

All of them extend `BaseEnum`, which adds `choices()` (every value) and `tag()` (the first three letters, used in IDs).

`NewsCategory.map_category` maps a publisher's free-text section name onto Hyplate categories. Keywords match at the start of a word, ignoring case, and results come back in a fixed order:

```python
from hyplate_schemas.core import NewsCategory

NewsCategory.map_category("Business & Tech")
# [NewsCategory.ECONOMY, NewsCategory.MONEY, NewsCategory.SCIENCE, NewsCategory.TECHNOLOGY]
```

### Settings

`BaseEnv` is a `pydantic-settings` class that reads from environment variables and from a `.env` file in the working directory. Variable names are case-insensitive, and keys it does not recognise are ignored. Subclass it to add settings for a service.

| Class | Setting | Default |
| --- | --- | --- |
| `BaseEnv` | `package` | `hyplate` |
| | `hf_home` | `~/.cache/huggingface` |
| | `hf_inference_endpoint` | `https://api-inference.huggingface.co` |
| | `hf_hub_disable_telemetry` | `1` |
| | `github_user` | `eneyi` |
| | `github_organization` | `hyplate` |
| `CDNConfig` | `cdn` | `dosp` (DigitalOcean Spaces); `aws` for S3 |
| | `dosp_region` | `lon1` |
| | `aws_region` | `eu-west-2` |
| `BaseDatabaseConfig` | `item_ttl_hours` | `6` |
| | `item_ttl_days` | `8` |
| | `item_ttl_months` | `1` |
| | `item_ttl_years` | `5` |

`CDNConfig` derives the storage locations from these values:

```python
from hyplate_schemas.core import CDNConfig

config = CDNConfig()

config.endpoint  # 'https://hyplate.lon1.digitaloceanspaces.com'
config.files_store  # 'https://hyplate.lon1.digitaloceanspaces.com/hyplate/files'
config.get_store("audio")  # 'https://hyplate.lon1.digitaloceanspaces.com/hyplate/files/audio'
```

### Helpers

Every schema also inherits a few small helpers:

| Helper | Does |
| --- | --- |
| `make_id(data)` | 16-character BLAKE2b hex digest of `str(data)`; the basis of every ID |
| `parse_date(text)` | Finds a date anywhere in a string and returns a UTC Unix timestamp |
| `now()` | Current time in UTC |
| `batch(items, max_batch_size)` | Yields lists of up to `max_batch_size` items (default 50) |
| `impersonate_request(url, func)` | Browser-impersonating request; returns `None` on any failure |
| `get_ua()`, `get_port()` | A random user agent; a free TCP port |

`BaseAbstractFactory` is an abstract interface for services that build items of a given type.

## Known issues

- **`ArticleSchema.to_dynamo()` writes `meta_id: None`**, and its `content_key` ends in `None`. It reads `meta_id` from the `meta` section, which doesn't have one; the ID lives on the article. A strict `xfail` test in `tests/lib/test_article.py` tracks this.
- **The console script is broken.** `pyproject.toml` declares `hyplate-schemas = "hyplate_schemas:main"`, but there is no `main()`. Running the installed command fails.
- **`pytest` and `ruff` are runtime dependencies.** They are listed under `dependencies`, not a dev group, so every service that installs this package gets them too.
- **Field names are case-sensitive on input.** `Note(NOTE_TEXT="hi")` fails.
- **`NewsCategory.map_category` matches word starts, not whole words**, so "Taxi" maps to `ECONOMY` and `MONEY` (from "tax").
- **`parse_date` reads a date without a timezone as local machine time.** Pass dates with an explicit offset to get the same timestamp on every server.
- **`MimeType.from_mime_type` returns `HTML` for any type it does not recognise**, including `text/plain`.
- **A port from `get_port()` is only free at the moment of the call.** Another process can take it before it is used.

## Project layout

```
src/hyplate_schemas/
├── core/          base classes, ItemSchema, BaseUrl, enums, settings
└── lib/
    ├── article/   article schema and its four sections
    ├── entity/    named-entity schemas (person and organisation implemented)
    ├── file/      audio, video, image and document files
    ├── source/    publisher and locale schemas
    └── ...        podcast, transcript, job (empty)
tests/             pytest suite for core and every implemented lib module
docs/              repository plan
```

## Conventions

- Fields carry a prefix for the part of the record they describe: `meta_`, `cont_`, `nlp_`, `met_`, `ent_`, `ref_`, `file_`, `src_`. `ArticleSchema` relies on this to split flat data into sections.
- IDs are deterministic: a short type tag, `_`, and a hash of a stable key (canonical URL, file URL or path, Wikidata ID).
- Timestamps are Unix floats in UTC.
- Give every field a `title`, a `description` and `examples`. The examples feed `mock_me()`, so each one must be a valid value for its field. For a list field, each example is itself a list.
- Schemas build their example data when the module is imported, so a bad example fails at import, not at first use.
- Breaking changes to a shared record need a major version bump and migration notes.

## Development

Run the same checks as CI ([.github/workflows/pytest.yaml](.github/workflows/pytest.yaml)):

```sh
uv sync --locked
uv run ruff check
uv run pytest tests
```

The suite replaces the HTTP client with a mock, so it needs no network access and never reads your `.env`. At the time of the move it gives 431 passed and 1 expected failure (the `to_dynamo` bug above).

Format with [Ruff](https://docs.astral.sh/ruff/):

```sh
uv run ruff format src tests
```

Keep secrets, production data and private test data out of Git. Use synthetic fixtures.
