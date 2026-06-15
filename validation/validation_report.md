# Validation report

## Ontology file validated

The ontology file validated in Protege was:

```text
ontology/eu-ai-act-ontology.ttl
```

The Turtle file was updated after the first Protege check to remove an inconsistency caused by a language-tagged literal on `euaia:modelScopeNote` where the property range was `xsd:string`. The corrected file is now the main ontology file in this package.

## Protege validation

The corrected ontology was opened successfully in Protege. The following elements were visible in the interface:

- Ontology metadata and ontology IRI
- Class hierarchy
- Object properties and data properties
- Individuals grouped by class
- Risk categories
- Prohibited practices
- Obligations
- High-risk areas

The HermiT reasoner was run in Protege. Protege showed the reasoner as active and did not display any inconsistency warning. Therefore, the ontology was considered logically consistent for this proof-of-concept validation.

## Protege screenshots included

Screenshots are stored in:

```text
validation/protege_screenshots/
```

Included screenshots:

1. `01_active_ontology_metrics_reasoner_active.png` - ontology metadata, metrics, and reasoner active status.
2. `02_class_hierarchy_expanded.png` - expanded class hierarchy under `AI Act entity`.
3. `03_individuals_risk_category.png` - risk category individuals.
4. `04_individuals_prohibited_practice.png` - prohibited practice individuals.
5. `05_individuals_obligation.png` - obligation individuals.
6. `06_individuals_high_risk_area.png` - high-risk area individuals.

## Protege metrics observed

The Protege metrics screenshot reports:

```text
Axiom count: 933
Logical axiom count: 590
Declaration axiom count: 43
Class count: 33
Object property count: 10
Data property count: 4
Individual count: 96
Annotation property count: 10
```

## Programmatic validation

The ontology was also parsed with `rdflib` and example SPARQL competency queries were executed. The parsed graph contains 941 RDF triples. Query outputs are stored in:

```text
validation/sparql_results.txt
```

## Validation statement

The ontology file `ontology/eu-ai-act-ontology.ttl` was opened successfully in Protege. The class hierarchy, ontology metadata, object properties, data properties, and individuals were visible. The HermiT reasoner was run, and Protege showed the reasoner as active without displaying any inconsistency warning. Therefore, the ontology was considered logically consistent for this proof-of-concept validation.
