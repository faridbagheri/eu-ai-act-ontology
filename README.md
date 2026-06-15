# EUAIAct-Onto: Proof-of-concept ontology for the EU AI Act

This repository contains a lightweight ontology capturing the core structure of the EU AI Act. It was prepared as an interview task demonstrating rapid ontology construction, AI-assisted extraction, principled modelling choices, validation, and queryability.

## What is modelled

- AI Act risk categories: unacceptable risk, high risk, limited risk, minimal/no risk
- Article 5 prohibited practices
- Article 6 and Annex III high-risk areas and example high-risk AI systems
- Core actors: providers, deployers, importers, distributors, authorities, AI Office, notified bodies
- Major obligations: risk management, data governance, technical documentation, logging, transparency, human oversight, accuracy/robustness/cybersecurity, quality management, documentation keeping, deployer duties, FRIA, registration, post-market monitoring, and serious incident reporting

## Main files

```text
ontology/eu-ai-act-ontology.ttl      # Main ontology in Turtle
ontology/eu-ai-act-ontology.owl      # RDF/XML export
docs/short_documentation.md          # Short documentation note
docs/short_documentation.pdf         # PDF version of the note
data/verified_concepts.csv           # Manually checked extraction table
data/verified_concepts.json          # Same data in JSON
prompts/*.md                         # Prompts used in the AI-assisted workflow
queries/*.rq                         # SPARQL competency queries
scripts/generate_ontology.py         # Reproducible ontology generation script
scripts/run_sparql_queries.py        # Query execution script
validation/*                         # Metrics, validation output, and Protege screenshots
```

## How to regenerate the ontology

```bash
python scripts/generate_ontology.py
```

## How to run SPARQL queries

```bash
python scripts/run_sparql_queries.py
```

## Protege validation status

The corrected ontology file `ontology/eu-ai-act-ontology.ttl` was opened in Protege and validated with the HermiT reasoner. Protege showed **Reasoner active** and no inconsistency warning after the correction. Evidence screenshots are included in `validation/protege_screenshots/`.

## How to validate again in Protege

1. Open Protege.
2. Load `ontology/eu-ai-act-ontology.ttl`.
3. Check that classes, properties, and individuals are visible.
4. Start a standard reasoner such as HermiT or ELK.
5. Confirm that the ontology is logically consistent.
6. Compare with the screenshots in `validation/protege_screenshots/`.
7. Run the provided SPARQL queries in Protege or with rdflib.

## Modelling note

The ontology is intentionally small. It is a proof of concept for legal/regulatory knowledge modelling, not a full legal compliance system.
