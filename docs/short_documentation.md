# EUAIAct-Onto: Short documentation note

## Scope
EUAIAct-Onto is a lightweight proof-of-concept ontology for Regulation (EU) 2024/1689, the EU AI Act. The model focuses on the regulatory backbone needed for fast querying and traceability: risk categories, prohibited practices, high-risk AI systems, core actors, and major obligations. The ontology intentionally does not model every article of the Act. It covers Article 5 prohibited practices, Article 6 and Annex III high-risk areas, Articles 9-15 high-risk requirements, selected provider obligations from Articles 16-18, selected deployer obligations from Articles 26-27, and selected registration/monitoring/reporting obligations.

## AI-assisted pipeline
The pipeline followed four steps. First, official sources were selected: EUR-Lex for the legal text and the European Commission AI Act page for the risk-based summary. Second, an LLM-assisted extraction prompt was used to produce candidate concepts, actors, obligations, and article references. Third, candidate outputs were manually checked against the official source text and stored in `data/verified_concepts.csv` and `data/verified_concepts.json`. Fourth, the verified table was converted into OWL/RDF Turtle using `scripts/generate_ontology.py`. The LLM was used as an assistant for extraction and structuring, not as the final legal authority.

## Modelling decisions
The ontology is deliberately lightweight. `ProhibitedPractice` is modelled as a type of `AIUseCase` and linked to `UnacceptableRisk` and `Article5`. High-risk AI systems are represented as individuals of `HighRiskAISystem`, linked to `HighRisk`, `Article6`, and `AnnexIII`. Obligations are represented as instances of `euaia:Obligation` and `odrl:Duty`, linked to responsible actor roles such as `ProviderRole` and `DeployerRole`. SKOS is reused for risk categories and high-risk areas because these are controlled vocabularies. ODRL is reused because the task includes duties and prohibitions. Dublin Core metadata is used for title, creator, description, source, and creation date.

## Competency questions
1. Which AI practices are prohibited under Article 5?
2. Which obligations apply to providers of high-risk AI systems?
3. Which obligations apply to deployers of high-risk AI systems?
4. Which high-risk areas and example systems are represented from Annex III?
5. Which article or annex supports each obligation, prohibited practice, or high-risk system?

## Example SPARQL queries
Queries are provided in the `queries/` folder. They cover prohibited practices, provider obligations, deployer obligations, high-risk areas and systems, high-risk system obligations, and article traceability.

## Validation and preliminary metrics
The ontology was parsed successfully with rdflib and example SPARQL queries were executed using `scripts/run_sparql_queries.py`. The corrected ontology file `ontology/eu-ai-act-ontology.ttl` was then opened in Protege and checked with the HermiT reasoner. Protege showed the reasoner as active without displaying an inconsistency warning, so the ontology was considered logically consistent for this proof of concept. Screenshots of the Protege validation are included in `validation/protege_screenshots/`. Metrics are stored in `validation/metrics.json`; the Protege screenshot reports 933 axioms, 33 classes, 10 object properties, 4 data properties, and 96 individuals.

## Limitations and future work
This is not a legal compliance engine and should not be presented as legal advice. It supports navigation, traceability, and preliminary compliance-oriented querying. Future work could add SHACL validation, richer ODRL policies, DPV alignment for data-processing concepts, detailed modelling of GPAI obligations, multilingual labels, and a larger evaluation against expert-created competency questions.
