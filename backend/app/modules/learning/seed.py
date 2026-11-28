from ...models.entities import Company, Problem, Subject, Topic
from .content import LESSONS, ROADMAP, SUBJECTS

COMPANIES = [
    "Google",
    "Microsoft",
    "Amazon",
    "Meta",
    "Apple",
    "Adobe",
    "NVIDIA",
    "Oracle",
    "Qualcomm",
    "Salesforce",
    "Atlassian",
    "Uber",
    "Flipkart",
    "Walmart",
    "Infosys",
    "TCS",
    "Accenture",
    "Cognizant",
    "Capgemini",
]


def seed(db, commit=True):
    for i, (identity, title, description) in enumerate(SUBJECTS):
        if not db.get(Subject, identity):
            db.add(Subject(id=identity, title=title, description=description, position=i))
    db.flush()
    available = {item["title"].lower(): item for item in LESSONS if item["subject_id"] == "dsa"}
    seen = set()
    position = 0
    for level, titles in ROADMAP:
        for title in titles:
            live = available.get(title.lower())
            identity = live["id"] if live else "roadmap-" + title.lower().replace(" ", "-")
            if identity in seen:
                continue
            seen.add(identity)
            if not db.get(Topic, identity):
                db.add(
                    Topic(**live, position=position)
                    if live
                    else Topic(
                        id=identity,
                        title=title,
                        subject_id="dsa",
                        level=level,
                        position=position,
                        content={"status": "planned"},
                    )
                )
            position += 1
    for item in LESSONS:
        if item["id"] not in seen and not db.get(Topic, item["id"]):
            db.add(Topic(**item, position=position))
            position += 1
    from ..leetcode.bank import source_problems
    from .engine import digest
    from .publication import manifest, valid_certificate

    for p in source_problems():
        certificate = manifest().get("problems", {}).get(p["id"], {})
        if not valid_certificate(certificate, digest(p), "problems"):
            continue
        existing = db.get(Problem, p["id"])
        if not existing:
            db.add(Problem(**p))
        else:
            # Stable source-owned IDs keep attempts/bookmarks while fixing content.
            for key, value in p.items():
                setattr(existing, key, value)
    for name in COMPANIES:
        identity = name.lower()
        if not db.get(Company, identity):
            db.add(
                Company(
                    id=identity,
                    name=name,
                    data={
                        "overview": f"Personal preparation workspace for {name}. Attach a specific role's official job description before relying on eligibility or interview requirements.",
                        "reliability": "Preparation template · no verified hiring claims",
                        "source": None,
                        "verified_at": None,
                        "role": "Software engineering · personal target",
                        "notes": "",
                        "priorities": [
                            "big-o",
                            "arrays",
                            "hashing",
                            "binary-search",
                            "bfs",
                            "processes",
                            "sql-joins",
                            "encapsulation",
                        ],
                        "requirements": "Not verified for a specific role or location.",
                        "rounds": "Not verified. Consult the official posting or recruiter.",
                        "priority_basis": "General software-engineering foundations selected by CSForge; these are not company-specific frequencies or requirements.",
                    },
                )
            )
    if commit:
        db.commit()
    from .engine import seed_learning

    seed_learning(db, commit=commit)
