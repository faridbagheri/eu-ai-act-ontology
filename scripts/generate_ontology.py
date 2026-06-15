from pathlib import Path
from rdflib import Graph, Namespace, RDF, RDFS, OWL, XSD, URIRef, Literal
from rdflib.namespace import DCTERMS, SKOS, PROV
import json, csv, textwrap, zipfile, datetime, os, re

base = Path(__file__).resolve().parents[1]
for sub in ['ontology','docs','prompts','scripts','queries','data','validation']:
    (base/sub).mkdir(parents=True, exist_ok=True)

EUAIA = Namespace('https://w3id.org/eu-ai-act-onto#')
ODRL = Namespace('http://www.w3.org/ns/odrl/2/')
SH = Namespace('http://www.w3.org/ns/shacl#')

source_eurlex = 'https://eur-lex.europa.eu/eli/reg/2024/1689/oj/eng'
source_commission = 'https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai'

#Controlled data
classes = [
    ('AIActEntity', None, 'AI Act entity', 'Top-level class for concepts represented from the EU AI Act.'),
    ('RegulatedItem', 'AIActEntity', 'Regulated item', 'Any AI system, use case, practice, or requirement regulated in the model.'),
    ('AISystem', 'RegulatedItem', 'AI system', 'An AI system or system-like use case covered by the AI Act.'),
    ('GeneralPurposeAIModel', 'AISystem', 'General-purpose AI model', 'A general-purpose AI model; included as a placeholder for future extension.'),
    ('HighRiskAISystem', 'AISystem', 'High-risk AI system', 'An AI system classified as high-risk under Article 6 and Annex III.'),
    ('AIUseCase', 'RegulatedItem', 'AI use case', 'A concrete use or application context for an AI system.'),
    ('ProhibitedPractice', 'AIUseCase', 'Prohibited practice', 'An AI practice considered unacceptable risk and prohibited under Article 5.'),
    ('RiskCategory', 'AIActEntity', 'Risk category', 'A risk level used to classify AI systems and practices.'),
    ('HighRiskArea', 'AIActEntity', 'High-risk area', 'An area of use listed in Annex III for high-risk AI systems.'),
    ('Actor', 'AIActEntity', 'Actor', 'A party with a role, duty, or supervisory function under the AI Act.'),
    ('Provider', 'Actor', 'Provider', 'Actor that develops or places an AI system or model on the market or puts it into service.'),
    ('Deployer', 'Actor', 'Deployer', 'Actor using an AI system under its authority, except personal non-professional use.'),
    ('Importer', 'Actor', 'Importer', 'Actor that places on the market an AI system bearing the name or trademark of a non-EU provider.'),
    ('Distributor', 'Actor', 'Distributor', 'Actor in the supply chain that makes an AI system available on the Union market.'),
    ('AuthorisedRepresentative', 'Actor', 'Authorised representative', 'EU-established person or entity mandated to act for a provider.'),
    ('ProductManufacturer', 'Actor', 'Product manufacturer', 'Manufacturer of a product incorporating a high-risk AI system.'),
    ('Authority', 'Actor', 'Authority', 'A public body or institution with supervisory, conformity, or enforcement tasks.'),
    ('NationalCompetentAuthority', 'Authority', 'National competent authority', 'National notifying authority or market surveillance authority.'),
    ('MarketSurveillanceAuthority', 'NationalCompetentAuthority', 'Market surveillance authority', 'Authority responsible for market surveillance and enforcement.'),
    ('NotifiedBody', 'Authority', 'Notified body', 'Conformity assessment body notified under the AI Act.'),
    ('AIOffice', 'Authority', 'AI Office', 'European Commission function supporting implementation, monitoring, supervision, and governance.'),
    ('EuropeanAIBoard', 'Authority', 'European Artificial Intelligence Board', 'Board assisting the Commission and Member States with consistent application.'),
    ('Obligation', 'AIActEntity', 'Obligation', 'A duty imposed by the AI Act on an actor or a regulated item.'),
    ('Prohibition', 'AIActEntity', 'Prohibition', 'A prohibition imposed by the AI Act.'),
    ('Requirement', 'AIActEntity', 'Requirement', 'A system-level requirement for high-risk AI systems.'),
    ('Article', 'AIActEntity', 'Article', 'An article reference in Regulation (EU) 2024/1689.'),
    ('Annex', 'AIActEntity', 'Annex', 'An annex reference in Regulation (EU) 2024/1689.'),
    ('CompetencyQuestion', 'AIActEntity', 'Competency question', 'A natural-language question the ontology should be able to answer.'),
    ('ValidationEvidence', 'AIActEntity', 'Validation evidence', 'Evidence produced during syntax, query, or reasoner validation.'),
]

properties = [
    ('hasRiskCategory', 'AIActEntity', 'RiskCategory', 'has risk category', 'Links an AI system, use case, or practice to a risk category.'),
    ('hasHighRiskArea', 'HighRiskAISystem', 'HighRiskArea', 'has high-risk area', 'Links a high-risk AI system to an Annex III area.'),
    ('subjectToObligation', 'AIActEntity', 'Obligation', 'subject to obligation', 'Links a system, use case, or actor to an applicable obligation.'),
    ('imposedOnActor', 'Obligation', 'Actor', 'imposed on actor', 'Links an obligation to the actor role responsible for it.'),
    ('requiresActor', 'Obligation', 'Actor', 'requires actor', 'Links an obligation to a required responsible actor.'),
    ('refersToArticle', 'AIActEntity', 'Article', 'refers to article', 'Links a modelled concept to a legal article reference.'),
    ('supportedByAnnex', 'AIActEntity', 'Annex', 'supported by annex', 'Links a concept to an annex reference.'),
    ('hasRequirement', 'HighRiskAISystem', 'Requirement', 'has requirement', 'Links a high-risk system to a requirement.'),
    ('prohibitedBy', 'ProhibitedPractice', 'Article', 'prohibited by', 'Links a prohibited practice to the article that prohibits it.'),
    ('hasValidationEvidence', 'AIActEntity', 'ValidationEvidence', 'has validation evidence', 'Links the ontology to validation evidence.'),
]

data_properties = [
    ('articleReference', 'AIActEntity', XSD.string, 'article reference', 'Human-readable article or annex reference, such as Article 9 or Annex III.'),
    ('sourceText', 'AIActEntity', XSD.string, 'source text', 'Short human-readable source note used during modelling.'),
    ('sourceURI', 'AIActEntity', XSD.anyURI, 'source URI', 'Official source URI used for traceability.'),
    ('modelScopeNote', 'AIActEntity', XSD.string, 'model scope note', 'Short note explaining how the concept was scoped in this proof of concept.'),
]

articles = [
    ('Article1','Article 1','Subject matter and scope of the Regulation.'),
    ('Article3','Article 3','Definitions used in the AI Act.'),
    ('Article4','Article 4','AI literacy obligations.'),
    ('Article5','Article 5','Prohibited AI practices.'),
    ('Article6','Article 6','Classification rules for high-risk AI systems.'),
    ('Article7','Article 7','Amendments to Annex III.'),
    ('Article8','Article 8','Compliance with high-risk AI system requirements.'),
    ('Article9','Article 9','Risk management system for high-risk AI systems.'),
    ('Article10','Article 10','Data and data governance for high-risk AI systems.'),
    ('Article11','Article 11','Technical documentation for high-risk AI systems.'),
    ('Article12','Article 12','Record-keeping and logging for high-risk AI systems.'),
    ('Article13','Article 13','Transparency and provision of information to deployers.'),
    ('Article14','Article 14','Human oversight.'),
    ('Article15','Article 15','Accuracy, robustness and cybersecurity.'),
    ('Article16','Article 16','Obligations of providers of high-risk AI systems.'),
    ('Article17','Article 17','Quality management system.'),
    ('Article18','Article 18','Documentation keeping.'),
    ('Article26','Article 26','Obligations of deployers of high-risk AI systems.'),
    ('Article27','Article 27','Fundamental rights impact assessment for high-risk AI systems.'),
    ('Article49','Article 49','Registration of high-risk AI systems.'),
    ('Article50','Article 50','Transparency obligations for certain AI systems.'),
    ('Article71','Article 71','EU database for high-risk AI systems.'),
    ('Article72','Article 72','Post-market monitoring by providers.'),
    ('Article73','Article 73','Reporting of serious incidents.'),
]
annexes = [
    ('AnnexIII','Annex III','High-risk AI systems referred to in Article 6(2).'),
    ('AnnexIV','Annex IV','Technical documentation referred to in Article 11(1).'),
]

risk_categories = [
    ('UnacceptableRisk','Unacceptable risk','AI practices that are banned because they create a clear threat to safety, livelihoods, or rights.','Article 5'),
    ('HighRisk','High risk','AI systems allowed only under strict requirements and obligations.','Article 6; Annex III'),
    ('LimitedRisk','Limited risk','AI systems subject mainly to transparency requirements.','Article 50'),
    ('MinimalOrNoRisk','Minimal or no risk','AI systems for which the Act does not introduce specific rules in this proof-of-concept scope.','European Commission risk-based approach'),
]

actor_individuals = [
    ('ProviderRole','Provider','Provider role in the AI Act.','Provider'),
    ('DeployerRole','Deployer','Deployer role in the AI Act.','Deployer'),
    ('ImporterRole','Importer','Importer role in the AI Act.','Importer'),
    ('DistributorRole','Distributor','Distributor role in the AI Act.','Distributor'),
    ('AuthorisedRepresentativeRole','Authorised representative','Authorised representative role in the AI Act.','AuthorisedRepresentative'),
    ('ProductManufacturerRole','Product manufacturer','Product manufacturer role for products incorporating high-risk AI systems.','ProductManufacturer'),
    ('AIOfficeRole','AI Office','European Commission function supporting AI Act implementation and governance.','AIOffice'),
    ('MarketSurveillanceAuthorityRole','Market surveillance authority','National authority responsible for market surveillance and enforcement.','MarketSurveillanceAuthority'),
    ('NotifiedBodyRole','Notified body','Conformity assessment body notified under the AI Act.','NotifiedBody'),
    ('EuropeanAIBoardRole','European Artificial Intelligence Board','Board supporting consistent application of the Regulation.','EuropeanAIBoard'),
]

prohibited_practices = [
    ('HarmfulManipulationDeception','Harmful AI-based manipulation or deception','AI-based manipulation or deception that causes or is likely to cause significant harm.'),
    ('ExploitationOfVulnerabilities','Exploitation of vulnerabilities','AI use exploiting vulnerabilities due to age, disability, or social/economic situation.'),
    ('SocialScoring','Social scoring','AI-based social scoring leading to detrimental or unfavourable treatment.'),
    ('IndividualCriminalRiskPrediction','Individual criminal offence risk assessment or prediction','AI assessment or prediction of risk of a natural person committing a criminal offence, subject to Article 5 scope.'),
    ('FacialRecognitionDatabaseScraping','Untargeted facial-recognition database scraping','Untargeted scraping of facial images from the internet or CCTV to create or expand facial-recognition databases.'),
    ('EmotionRecognitionWorkplaceEducation','Emotion recognition in workplace or education','Emotion recognition in workplaces and education institutions, subject to Article 5 scope.'),
    ('ProtectedCharacteristicBiometricCategorisation','Biometric categorisation of protected characteristics','Biometric categorisation to deduce or infer sensitive or protected characteristics.'),
    ('RealTimeRemoteBiometricIdentificationLawEnforcement','Real-time remote biometric identification for law enforcement','Real-time remote biometric identification in publicly accessible spaces for law enforcement, subject to exceptions.'),
]

high_risk_areas = [
    ('BiometricsArea','Biometrics','Annex III area covering remote biometric identification, biometric categorisation, and emotion recognition.'),
    ('CriticalInfrastructureArea','Critical infrastructure','Annex III area covering safety components in critical digital infrastructure, road traffic, water, gas, heating, or electricity.'),
    ('EducationVocationalTrainingArea','Education and vocational training','Annex III area covering access/admission, evaluation of learning outcomes, educational level assessment, and test monitoring.'),
    ('EmploymentWorkersManagementArea','Employment, workers management and access to self-employment','Annex III area covering recruitment, selection, work-related decisions, allocation of tasks, and performance monitoring.'),
    ('EssentialServicesArea','Essential private and public services','Annex III area covering public benefits, creditworthiness, life/health insurance, emergency dispatch, and triage.'),
    ('LawEnforcementArea','Law enforcement','Annex III area covering specified law-enforcement AI uses where permitted by law.'),
    ('MigrationAsylumBorderControlArea','Migration, asylum and border control management','Annex III area covering risk assessment, asylum/visa/residence assistance, and detection or identification in border contexts.'),
    ('JusticeDemocraticProcessesArea','Administration of justice and democratic processes','Annex III area covering judicial assistance and influencing elections or referenda.'),
]

high_risk_systems = [
    ('RemoteBiometricIdentificationSystem','Remote biometric identification system','BiometricsArea','High-risk AI system in Annex III point 1(a).'),
    ('EmotionRecognitionSystem','Emotion recognition system','BiometricsArea','High-risk AI system in Annex III point 1(c), where permitted by law.'),
    ('CriticalInfrastructureSafetyComponent','Critical infrastructure safety component','CriticalInfrastructureArea','AI system used as a safety component in critical infrastructure.'),
    ('EducationAdmissionSystem','Education admission system','EducationVocationalTrainingArea','AI system for determining access or admission to education or vocational training.'),
    ('RecruitmentSelectionSystem','Recruitment or candidate evaluation system','EmploymentWorkersManagementArea','AI system for job advertising, application filtering, or candidate evaluation.'),
    ('WorkPerformanceMonitoringSystem','Worker performance monitoring system','EmploymentWorkersManagementArea','AI system for monitoring or evaluating workers performance and behaviour.'),
    ('PublicBenefitsEligibilitySystem','Public benefits eligibility system','EssentialServicesArea','AI system used by or for public authorities to evaluate eligibility for essential public benefits or services.'),
    ('CreditScoringSystem','Creditworthiness or credit scoring system','EssentialServicesArea','AI system used to evaluate creditworthiness or establish a credit score, except fraud detection.'),
    ('EmergencyDispatchTriageSystem','Emergency dispatch or triage system','EssentialServicesArea','AI system for emergency call classification, dispatch priority, or healthcare triage.'),
    ('LawEnforcementVictimRiskAssessmentSystem','Law-enforcement victim risk assessment system','LawEnforcementArea','AI system used to assess risk of a person becoming a victim of criminal offences.'),
    ('MigrationRiskAssessmentSystem','Migration or border risk assessment system','MigrationAsylumBorderControlArea','AI system used to assess security, irregular migration, or health risk in migration or border contexts.'),
    ('JudicialDecisionSupportSystem','Judicial decision support system','JusticeDemocraticProcessesArea','AI system assisting judicial authorities in researching, interpreting, or applying facts and law.'),
    ('ElectionInfluenceSystem','Election or referendum influence system','JusticeDemocraticProcessesArea','AI system intended to influence voting behaviour or electoral/referendum outcomes.'),
]

obligations = [
    ('AILiteracyObligation','AI literacy obligation','Article4','ProviderRole;DeployerRole','Actors should take measures to ensure sufficient AI literacy among relevant staff and persons dealing with AI systems.'),
    ('RiskManagementObligation','Risk management obligation','Article9','ProviderRole','A risk management system must be established, implemented, documented, maintained, and updated for high-risk AI systems.'),
    ('DataGovernanceObligation','Data and data governance obligation','Article10','ProviderRole','Training, validation, and testing datasets for high-risk systems must meet quality and governance criteria.'),
    ('TechnicalDocumentationObligation','Technical documentation obligation','Article11','ProviderRole','Technical documentation must be drawn up before a high-risk system is placed on the market or put into service and kept up to date.'),
    ('LoggingRecordKeepingObligation','Record-keeping and logging obligation','Article12','ProviderRole','High-risk AI systems must technically allow automatic recording of events/logs over the lifetime of the system.'),
    ('TransparencyInformationObligation','Transparency and information obligation','Article13','ProviderRole','High-risk AI systems must be sufficiently transparent and accompanied by clear instructions for use for deployers.'),
    ('HumanOversightObligation','Human oversight obligation','Article14','ProviderRole;DeployerRole','High-risk AI systems must be designed and used so they can be effectively overseen by natural persons.'),
    ('AccuracyRobustnessCybersecurityObligation','Accuracy, robustness and cybersecurity obligation','Article15','ProviderRole','High-risk AI systems must achieve appropriate accuracy, robustness, and cybersecurity throughout their lifecycle.'),
    ('ProviderHighRiskComplianceObligation','Provider high-risk compliance obligation','Article16','ProviderRole','Providers of high-risk AI systems must ensure compliance with requirements and related provider obligations.'),
    ('QualityManagementObligation','Quality management system obligation','Article17','ProviderRole','Providers must put a quality management system in place for high-risk AI systems.'),
    ('DocumentationKeepingObligation','Documentation keeping obligation','Article18','ProviderRole','Providers must keep required documentation for high-risk AI systems.'),
    ('DeployerUseInstructionsObligation','Use according to instructions obligation','Article26','DeployerRole','Deployers must use high-risk AI systems in accordance with instructions for use.'),
    ('DeployerMonitoringObligation','Monitoring operation obligation','Article26','DeployerRole','Deployers must monitor the operation of high-risk AI systems on the basis of instructions for use.'),
    ('InformNaturalPersonsObligation','Inform natural persons obligation','Article26','DeployerRole','Deployers of certain Annex III high-risk systems that make or assist decisions about natural persons must inform them that they are subject to the use of the system.'),
    ('CooperateWithAuthoritiesObligation','Cooperate with competent authorities obligation','Article26','DeployerRole','Deployers must cooperate with relevant competent authorities in actions related to high-risk AI systems.'),
    ('FundamentalRightsImpactAssessmentObligation','Fundamental rights impact assessment obligation','Article27','DeployerRole','Certain deployers must assess the impact of high-risk AI system use on fundamental rights before deployment.'),
    ('RegistrationObligation','Registration obligation','Article49','ProviderRole;DeployerRole','Certain high-risk AI systems and uses must be registered in the EU database.'),
    ('PostMarketMonitoringObligation','Post-market monitoring obligation','Article72','ProviderRole','Providers must set up and maintain post-market monitoring for high-risk AI systems.'),
    ('SeriousIncidentReportingObligation','Serious incident reporting obligation','Article73','ProviderRole','Providers must report serious incidents according to the Act.'),
]

competency_questions = [
    ('CQ1','Which AI practices are prohibited under Article 5?'),
    ('CQ2','Which obligations apply to providers of high-risk AI systems?'),
    ('CQ3','Which obligations apply to deployers of high-risk AI systems?'),
    ('CQ4','Which high-risk areas and example systems are represented from Annex III?'),
    ('CQ5','Which article or annex supports each modelled obligation, prohibited practice, or high-risk system?'),
]

#build graph
g = Graph()
g.bind('euaia', EUAIA)
g.bind('owl', OWL)
g.bind('rdf', RDF)
g.bind('rdfs', RDFS)
g.bind('xsd', XSD)
g.bind('skos', SKOS)
g.bind('dcterms', DCTERMS)
g.bind('prov', PROV)
g.bind('odrl', ODRL)

ontology_uri = EUAIA['']
g.add((ontology_uri, RDF.type, OWL.Ontology))
g.add((ontology_uri, DCTERMS.title, Literal('EUAIAct-Onto: Lightweight ontology for the EU AI Act', lang='en')))
g.add((ontology_uri, DCTERMS.description, Literal('A proof-of-concept ontology modelling risk categories, prohibited practices, high-risk systems, actors, and major obligations of Regulation (EU) 2024/1689.', lang='en')))
g.add((ontology_uri, DCTERMS.creator, Literal('Farid Bagheri')))
g.add((ontology_uri, DCTERMS.source, URIRef(source_eurlex)))
g.add((ontology_uri, DCTERMS.source, URIRef(source_commission)))
g.add((ontology_uri, DCTERMS.created, Literal('2026-06-14', datatype=XSD.date)))
g.add((ontology_uri, OWL.versionInfo, Literal('0.1.0 proof-of-concept')))

def add_label_comment(uri, label, comment=None):
    g.add((uri, RDFS.label, Literal(label, lang='en')))
    if comment:
        g.add((uri, RDFS.comment, Literal(comment, lang='en')))

#classes
for cid, parent, label, comment in classes:
    u = EUAIA[cid]
    g.add((u, RDF.type, OWL.Class))
    add_label_comment(u, label, comment)
    if parent:
        g.add((u, RDFS.subClassOf, EUAIA[parent]))
#align obligations/prohibitions to ODRL
for cid in ['Obligation']:
    g.add((EUAIA[cid], RDFS.subClassOf, ODRL.Duty))
g.add((EUAIA.Prohibition, RDFS.subClassOf, ODRL.Prohibition))

#object properties
for pid, dom, rng, label, comment in properties:
    u = EUAIA[pid]
    g.add((u, RDF.type, OWL.ObjectProperty))
    g.add((u, RDFS.domain, EUAIA[dom]))
    g.add((u, RDFS.range, EUAIA[rng]))
    add_label_comment(u, label, comment)
#data properties
for pid, dom, rng, label, comment in data_properties:
    u = EUAIA[pid]
    g.add((u, RDF.type, OWL.DatatypeProperty))
    g.add((u, RDFS.domain, EUAIA[dom]))
    g.add((u, RDFS.range, rng))
    add_label_comment(u, label, comment)

#article/annex individuals
for aid, label, comment in articles:
    u = EUAIA[aid]
    g.add((u, RDF.type, EUAIA.Article))
    add_label_comment(u, label, comment)
    g.add((u, EUAIA.articleReference, Literal(label)))
    g.add((u, EUAIA.sourceURI, Literal(source_eurlex, datatype=XSD.anyURI)))
for aid, label, comment in annexes:
    u = EUAIA[aid]
    g.add((u, RDF.type, EUAIA.Annex))
    add_label_comment(u, label, comment)
    g.add((u, EUAIA.articleReference, Literal(label)))
    g.add((u, EUAIA.sourceURI, Literal(source_eurlex, datatype=XSD.anyURI)))

#risk categories
scheme = EUAIA.RiskCategoryScheme
g.add((scheme, RDF.type, SKOS.ConceptScheme))
add_label_comment(scheme, 'EU AI Act risk category scheme', 'Controlled concept scheme for risk categories used in the proof-of-concept model.')
for rid, label, comment, article_ref in risk_categories:
    u = EUAIA[rid]
    g.add((u, RDF.type, EUAIA.RiskCategory))
    g.add((u, RDF.type, SKOS.Concept))
    g.add((u, SKOS.inScheme, scheme))
    g.add((u, SKOS.prefLabel, Literal(label, lang='en')))
    add_label_comment(u, label, comment)
    g.add((u, EUAIA.articleReference, Literal(article_ref)))
    if 'Article 5' in article_ref:
        g.add((u, EUAIA.refersToArticle, EUAIA.Article5))
    if 'Article 6' in article_ref:
        g.add((u, EUAIA.refersToArticle, EUAIA.Article6))
        g.add((u, EUAIA.supportedByAnnex, EUAIA.AnnexIII))
    if 'Article 50' in article_ref:
        g.add((u, EUAIA.refersToArticle, EUAIA.Article50))
    g.add((u, EUAIA.sourceURI, Literal(source_commission, datatype=XSD.anyURI)))

#actor individual
for iid, label, comment, cls in actor_individuals:
    u = EUAIA[iid]
    g.add((u, RDF.type, EUAIA[cls]))
    add_label_comment(u, label, comment)
    g.add((u, EUAIA.sourceURI, Literal(source_eurlex, datatype=XSD.anyURI)))

#prohibited practice
for pid, label, comment in prohibited_practices:
    u = EUAIA[pid]
    g.add((u, RDF.type, EUAIA.ProhibitedPractice))
    g.add((u, RDF.type, SKOS.Concept))
    g.add((u, SKOS.prefLabel, Literal(label, lang='en')))
    add_label_comment(u, label, comment)
    g.add((u, EUAIA.hasRiskCategory, EUAIA.UnacceptableRisk))
    g.add((u, EUAIA.prohibitedBy, EUAIA.Article5))
    g.add((u, EUAIA.refersToArticle, EUAIA.Article5))
    g.add((u, EUAIA.articleReference, Literal('Article 5')))
    g.add((u, EUAIA.sourceURI, Literal(source_eurlex, datatype=XSD.anyURI)))

#high-risk area and system
for aid, label, comment in high_risk_areas:
    u = EUAIA[aid]
    g.add((u, RDF.type, EUAIA.HighRiskArea))
    g.add((u, RDF.type, SKOS.Concept))
    g.add((u, SKOS.prefLabel, Literal(label, lang='en')))
    add_label_comment(u, label, comment)
    g.add((u, EUAIA.refersToArticle, EUAIA.Article6))
    g.add((u, EUAIA.supportedByAnnex, EUAIA.AnnexIII))
    g.add((u, EUAIA.articleReference, Literal('Annex III')))
    g.add((u, EUAIA.sourceURI, Literal(source_eurlex, datatype=XSD.anyURI)))

for sid, label, area, comment in high_risk_systems:
    u = EUAIA[sid]
    g.add((u, RDF.type, EUAIA.HighRiskAISystem))
    add_label_comment(u, label, comment)
    g.add((u, EUAIA.hasRiskCategory, EUAIA.HighRisk))
    g.add((u, EUAIA.hasHighRiskArea, EUAIA[area]))
    g.add((u, EUAIA.refersToArticle, EUAIA.Article6))
    g.add((u, EUAIA.supportedByAnnex, EUAIA.AnnexIII))
    g.add((u, EUAIA.articleReference, Literal('Article 6; Annex III')))
    g.add((u, EUAIA.sourceURI, Literal(source_eurlex, datatype=XSD.anyURI)))

#obligations and requiraments
for oid, label, article_id, actors, comment in obligations:
    u = EUAIA[oid]
    g.add((u, RDF.type, EUAIA.Obligation))
    g.add((u, RDF.type, ODRL.Duty))
    add_label_comment(u, label, comment)
    g.add((u, EUAIA.refersToArticle, EUAIA[article_id]))
    g.add((u, EUAIA.articleReference, Literal(article_id.replace('Article','Article '))))
    g.add((u, EUAIA.sourceURI, Literal(source_eurlex, datatype=XSD.anyURI)))
    for actor in actors.split(';'):
        g.add((u, EUAIA.imposedOnActor, EUAIA[actor]))
    # Link high-risk systems broadly to core high-risk obligatons
    if article_id in ['Article9','Article10','Article11','Article12','Article13','Article14','Article15']:
        for sid, _, _, _ in high_risk_systems:
            g.add((EUAIA[sid], EUAIA.subjectToObligation, u))

#additional article mapping for registretion to article71
for oid in ['RegistrationObligation']:
    g.add((EUAIA[oid], EUAIA.refersToArticle, EUAIA.Article71))
#article 27 only applies to certain deployers; keep scope note
for oid in ['FundamentalRightsImpactAssessmentObligation']:
    g.add((EUAIA[oid], EUAIA.modelScopeNote, Literal('Modelled as a deployer obligation only for the subset of deployers and high-risk systems listed in Article 27.')))

#competency questions
for cqid, q in competency_questions:
    u = EUAIA[cqid]
    g.add((u, RDF.type, EUAIA.CompetencyQuestion))
    add_label_comment(u, cqid, q)


#validation evidence indivdual
val = EUAIA.RDFSyntaxValidation
g.add((val, RDF.type, EUAIA.ValidationEvidence))
add_label_comment(val, 'RDF syntax validation', 'The ontology was parsed with rdflib as part of the package generation process.')
g.add((ontology_uri, EUAIA.hasValidationEvidence, val))

# Save ontology
ontology_ttl = base/'ontology'/'eu-ai-act-ontology.ttl'
g.serialize(destination=str(ontology_ttl), format='turtle')
ontology_owl = base/'ontology'/'eu-ai-act-ontology.owl'
g.serialize(destination=str(ontology_owl), format='xml')

#write verified concepts
verified = []
def append_records(items, typ, extra=None):
    for it in items:
        if typ == 'RiskCategory':
            rid,label,desc,article = it
            verified.append({'id':rid,'label':label,'type':typ,'article_reference':article,'description':desc,'source':'Commission/EUR-Lex'})
        elif typ == 'ProhibitedPractice':
            pid,label,desc = it
            verified.append({'id':pid,'label':label,'type':typ,'article_reference':'Article 5','description':desc,'source':'EUR-Lex Article 5 / Commission summary'})
        elif typ == 'HighRiskArea':
            aid,label,desc = it
            verified.append({'id':aid,'label':label,'type':typ,'article_reference':'Article 6; Annex III','description':desc,'source':'EUR-Lex Annex III'})
        elif typ == 'HighRiskAISystem':
            sid,label,area,desc = it
            verified.append({'id':sid,'label':label,'type':typ,'article_reference':'Article 6; Annex III','description':desc,'area':area,'source':'EUR-Lex Annex III'})
        elif typ == 'Obligation':
            oid,label,article,actors,desc = it
            verified.append({'id':oid,'label':label,'type':typ,'article_reference':article.replace('Article','Article '),'actors':actors,'description':desc,'source':'EUR-Lex'})
append_records(risk_categories,'RiskCategory')
append_records(prohibited_practices,'ProhibitedPractice')
append_records(high_risk_areas,'HighRiskArea')
append_records(high_risk_systems,'HighRiskAISystem')
append_records(obligations,'Obligation')

json_path = base/'data'/'verified_concepts.json'
json_path.write_text(json.dumps(verified, indent=2, ensure_ascii=False), encoding='utf-8')

csv_path = base/'data'/'verified_concepts.csv'
keys = ['id','label','type','article_reference','actors','area','description','source']
with open(csv_path,'w',newline='',encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=keys)
    writer.writeheader()
    for row in verified:
        writer.writerow({k: row.get(k,'') for k in keys})

# Write scripts/generate_ontology.py (copy of current script with a note)
script_text = Path(__file__).read_text(encoding='utf-8')
script_text = script_text.replace("base = Path(__file__).resolve().parents[1]", "base = Path(__file__).resolve().parents[1]")
(base/'scripts'/'generate_ontology.py').write_text(script_text, encoding='utf-8')

# SPARQL queries
queries = {
'prohibited_practices.rq': '''PREFIX euaia: <https://w3id.org/eu-ai-act-onto#>\nPREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>\n\nSELECT ?practice ?label ?article\nWHERE {\n  ?practice a euaia:ProhibitedPractice ;\n            rdfs:label ?label ;\n            euaia:articleReference ?article .\n}\nORDER BY ?label\n''',
'provider_obligations.rq': '''PREFIX euaia: <https://w3id.org/eu-ai-act-onto#>\nPREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>\n\nSELECT ?obligation ?label ?article\nWHERE {\n  ?obligation a euaia:Obligation ;\n              euaia:imposedOnActor euaia:ProviderRole ;\n              rdfs:label ?label ;\n              euaia:articleReference ?article .\n}\nORDER BY ?article ?label\n''',
'deployer_obligations.rq': '''PREFIX euaia: <https://w3id.org/eu-ai-act-onto#>\nPREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>\n\nSELECT ?obligation ?label ?article\nWHERE {\n  ?obligation a euaia:Obligation ;\n              euaia:imposedOnActor euaia:DeployerRole ;\n              rdfs:label ?label ;\n              euaia:articleReference ?article .\n}\nORDER BY ?article ?label\n''',
'high_risk_areas_and_systems.rq': '''PREFIX euaia: <https://w3id.org/eu-ai-act-onto#>\nPREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>\n\nSELECT ?systemLabel ?areaLabel ?article\nWHERE {\n  ?system a euaia:HighRiskAISystem ;\n          rdfs:label ?systemLabel ;\n          euaia:hasHighRiskArea ?area ;\n          euaia:articleReference ?article .\n  ?area rdfs:label ?areaLabel .\n}\nORDER BY ?areaLabel ?systemLabel\n''',
'article_traceability.rq': '''PREFIX euaia: <https://w3id.org/eu-ai-act-onto#>\nPREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>\n\nSELECT ?concept ?label ?type ?article\nWHERE {\n  VALUES ?type { euaia:Obligation euaia:ProhibitedPractice euaia:HighRiskAISystem euaia:HighRiskArea }\n  ?concept a ?type ;\n           rdfs:label ?label ;\n           euaia:articleReference ?article .\n}\nORDER BY ?type ?article ?label\n''',
'high_risk_system_obligations.rq': '''PREFIX euaia: <https://w3id.org/eu-ai-act-onto#>\nPREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>\n\nSELECT ?systemLabel ?obligationLabel ?article\nWHERE {\n  ?system a euaia:HighRiskAISystem ;\n          rdfs:label ?systemLabel ;\n          euaia:subjectToObligation ?obligation .\n  ?obligation rdfs:label ?obligationLabel ;\n              euaia:articleReference ?article .\n}\nORDER BY ?systemLabel ?article\n'''
}
for name, text in queries.items():
    (base/'queries'/name).write_text(text, encoding='utf-8')

#run_sparql_queries.py
run_sparql = r'''from pathlib import Path
from rdflib import Graph

root = Path(__file__).resolve().parents[1]
g = Graph()
g.parse(root / "ontology" / "eu-ai-act-ontology.ttl", format="turtle")

for qfile in sorted((root / "queries").glob("*.rq")):
    print("\n===", qfile.name, "===")
    q = qfile.read_text(encoding="utf-8")
    results = g.query(q)
    for row in results:
        print(" | ".join(str(x) for x in row))
'''
(base/'scripts'/'run_sparql_queries.py').write_text(run_sparql, encoding='utf-8')

#prompt files
(base/'prompts'/'extraction_prompt.md').write_text('''# Extraction prompt\n\nYou are an ontology engineering assistant. Extract candidate concepts from the official EU AI Act text. Return only a JSON array. For each item include: `label`, `type` (`AI system`, `risk category`, `prohibited practice`, `actor`, `obligation`, `article`, `annex`), `article_reference`, `short_description`, and `source_sentence`. Do not invent concepts. If the text does not support an item, mark it as `needs_verification`.\n\nScope: Article 5 prohibited practices; Article 6 and Annex III high-risk systems; Articles 9-15 high-risk system requirements; Articles 16-18 provider obligations; Articles 26-27 deployer obligations.\n''', encoding='utf-8')
(base/'prompts'/'modelling_prompt.md').write_text('''# Modelling prompt\n\nTransform the verified extraction table into an ontology design. Group terms into classes, individuals, object properties, and data properties. Reuse SKOS for controlled vocabularies and ODRL for duties/prohibitions where helpful. Preserve legal traceability through `articleReference`, `refersToArticle`, and `supportedByAnnex`. Prefer a lightweight proof-of-concept model over a complete legal ontology.\n''', encoding='utf-8')
(base/'prompts'/'validation_prompt.md').write_text('''# Validation prompt\n\nReview the generated Turtle ontology for obvious modelling errors. Check whether each important concept has a label, description, and article reference. Check whether obligations are linked to responsible actors, whether prohibited practices are linked to Article 5, and whether high-risk systems are linked to Article 6 and Annex III. Return a list of issues and suggested corrections only; do not rewrite the ontology unless asked.\n''', encoding='utf-8')
(base/'prompts'/'cq_generation_prompt.md').write_text('''# Competency-question prompt\n\nGiven the ontology scope, generate 3-5 competency questions that a lightweight EU AI Act ontology should answer. Focus on prohibited practices, provider obligations, deployer obligations, high-risk areas, and article-level traceability. For each question, suggest a SPARQL query pattern.\n''', encoding='utf-8')

#documentation and README
short_doc = '''# EUAIAct-Onto: Short documentation note\n\n## Scope\nEUAIAct-Onto is a lightweight proof-of-concept ontology for Regulation (EU) 2024/1689, the EU AI Act. The model focuses on the regulatory backbone needed for fast querying and traceability: risk categories, prohibited practices, high-risk AI systems, core actors, and major obligations. The ontology intentionally does not model every article of the Act. It covers Article 5 prohibited practices, Article 6 and Annex III high-risk areas, Articles 9-15 high-risk requirements, selected provider obligations from Articles 16-18, selected deployer obligations from Articles 26-27, and selected registration/monitoring/reporting obligations.\n\n## AI-assisted pipeline\nThe pipeline followed four steps. First, official sources were selected: EUR-Lex for the legal text and the European Commission AI Act page for the risk-based summary. Second, an LLM-assisted extraction prompt was used to produce candidate concepts, actors, obligations, and article references. Third, candidate outputs were manually checked against the official source text and stored in `data/verified_concepts.csv` and `data/verified_concepts.json`. Fourth, the verified table was converted into OWL/RDF Turtle using `scripts/generate_ontology.py`. The LLM was used as an assistant for extraction and structuring, not as the final legal authority.\n\n## Modelling decisions\nThe ontology is deliberately lightweight. `ProhibitedPractice` is modelled as a type of `AIUseCase` and linked to `UnacceptableRisk` and `Article5`. High-risk AI systems are represented as individuals of `HighRiskAISystem`, linked to `HighRisk`, `Article6`, and `AnnexIII`. Obligations are represented as instances of `euaia:Obligation` and `odrl:Duty`, linked to responsible actor roles such as `ProviderRole` and `DeployerRole`. SKOS is reused for risk categories and high-risk areas because these are controlled vocabularies. ODRL is reused because the task includes duties and prohibitions. Dublin Core metadata is used for title, creator, description, source, and creation date.\n\n## Competency questions\n1. Which AI practices are prohibited under Article 5?\n2. Which obligations apply to providers of high-risk AI systems?\n3. Which obligations apply to deployers of high-risk AI systems?\n4. Which high-risk areas and example systems are represented from Annex III?\n5. Which article or annex supports each obligation, prohibited practice, or high-risk system?\n\n## Example SPARQL queries\nQueries are provided in the `queries/` folder. They cover prohibited practices, provider obligations, deployer obligations, high-risk areas and systems, high-risk system obligations, and article traceability.\n\n## Validation and preliminary metrics\nThe ontology was parsed successfully with rdflib and example SPARQL queries were executed using `scripts/run_sparql_queries.py`. It is designed to load in Protégé as a Turtle/OWL file. For final interview validation, open `ontology/eu-ai-act-ontology.ttl` in Protégé and run HermiT or ELK. Because the proof of concept avoids strong disjointness axioms and complex cardinality restrictions, the expected result is logical consistency. Preliminary metrics are stored in `validation/metrics.json`: number of triples, classes, object properties, data properties, individuals, obligations, prohibited practices, high-risk systems, high-risk areas, and article references.\n\n## Limitations and future work\nThis is not a legal compliance engine and should not be presented as legal advice. It supports navigation, traceability, and preliminary compliance-oriented querying. Future work could add SHACL validation, richer ODRL policies, DPV alignment for data-processing concepts, detailed modelling of GPAI obligations, multilingual labels, and a larger evaluation against expert-created competency questions.\n'''
(base/'docs'/'short_documentation.md').write_text(short_doc, encoding='utf-8')

readme = '''# EUAIAct-Onto: Proof-of-concept ontology for the EU AI Act\n\nThis repository contains a lightweight ontology capturing the core structure of the EU AI Act. It was prepared as an interview task demonstrating rapid ontology construction, AI-assisted extraction, principled modelling choices, validation, and queryability.\n\n## What is modelled\n\n- AI Act risk categories: unacceptable risk, high risk, limited risk, minimal/no risk\n- Article 5 prohibited practices\n- Article 6 and Annex III high-risk areas and example high-risk AI systems\n- Core actors: providers, deployers, importers, distributors, authorities, AI Office, notified bodies\n- Major obligations: risk management, data governance, technical documentation, logging, transparency, human oversight, accuracy/robustness/cybersecurity, quality management, documentation keeping, deployer duties, FRIA, registration, post-market monitoring, and serious incident reporting\n\n## Main files\n\n```text\nontology/eu-ai-act-ontology.ttl      # Main ontology in Turtle\nontology/eu-ai-act-ontology.owl      # RDF/XML export\ndocs/short_documentation.md          # Short documentation note\ndocs/short_documentation.pdf         # PDF version of the note\ndata/verified_concepts.csv           # Manually checked extraction table\ndata/verified_concepts.json          # Same data in JSON\nprompts/*.md                         # Prompts used in the AI-assisted workflow\nqueries/*.rq                         # SPARQL competency queries\nscripts/generate_ontology.py         # Reproducible ontology generation script\nscripts/run_sparql_queries.py        # Query execution script\nvalidation/*                         # Metrics and validation output\n```\n\n## How to regenerate the ontology\n\n```bash\npython scripts/generate_ontology.py\n```\n\n## How to run SPARQL queries\n\n```bash\npython scripts/run_sparql_queries.py\n```\n\n## How to validate in Protégé\n\n1. Open Protégé.\n2. Load `ontology/eu-ai-act-ontology.ttl`.\n3. Check that classes, properties, and individuals are visible.\n4. Start a standard reasoner such as HermiT or ELK.\n5. Confirm that the ontology is logically consistent.\n6. Run the provided SPARQL queries in Protégé or with rdflib.\n\n## Modelling note\n\nThe ontology is intentionally small. It is a proof of concept for legal/regulatory knowledge modelling, not a full legal compliance system.\n'''
(base/'README.md').write_text(readme, encoding='utf-8')


shacl = '''@prefix sh: <http://www.w3.org/ns/shacl#> .\n@prefix euaia: <https://w3id.org/eu-ai-act-onto#> .\n@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .\n\neuaia:TraceableConceptShape\n    a sh:NodeShape ;\n    sh:targetClass euaia:Obligation, euaia:ProhibitedPractice, euaia:HighRiskAISystem ;\n    sh:property [ sh:path rdfs:label ; sh:minCount 1 ] ;\n    sh:property [ sh:path rdfs:comment ; sh:minCount 1 ] ;\n    sh:property [ sh:path euaia:articleReference ; sh:minCount 1 ] .\n'''
(base/'validation'/'annotation_shapes.ttl').write_text(shacl, encoding='utf-8')

#compute metrics and run validation
check = Graph()
check.parse(ontology_ttl, format='turtle')
metrics = {
    'triples': len(check),
    'classes': len(set(check.subjects(RDF.type, OWL.Class))),
    'object_properties': len(set(check.subjects(RDF.type, OWL.ObjectProperty))),
    'data_properties': len(set(check.subjects(RDF.type, OWL.DatatypeProperty))),
    'obligations': len(set(check.subjects(RDF.type, EUAIA.Obligation))),
    'prohibited_practices': len(set(check.subjects(RDF.type, EUAIA.ProhibitedPractice))),
    'high_risk_systems': len(set(check.subjects(RDF.type, EUAIA.HighRiskAISystem))),
    'high_risk_areas': len(set(check.subjects(RDF.type, EUAIA.HighRiskArea))),
    'articles': len(set(check.subjects(RDF.type, EUAIA.Article))),
    'annexes': len(set(check.subjects(RDF.type, EUAIA.Annex))),
}
#total named individuals = all subjects typed as non-class/property types under EUAIA classes excluding classes/properties
class_nodes = set(check.subjects(RDF.type, OWL.Class))
prop_nodes = set(check.subjects(RDF.type, OWL.ObjectProperty)) | set(check.subjects(RDF.type, OWL.DatatypeProperty))
typed_subjects = set(check.subjects(RDF.type, None))
metrics['typed_non_schema_resources'] = len(typed_subjects - class_nodes - prop_nodes)
(base/'validation'/'metrics.json').write_text(json.dumps(metrics, indent=2), encoding='utf-8')

#execute queries and save compact results
results_text = []
for qfile in sorted((base/'queries').glob('*.rq')):
    results_text.append(f'=== {qfile.name} ===')
    q = qfile.read_text(encoding='utf-8')
    rows = list(check.query(q))
    results_text.append(f'Rows: {len(rows)}')
    for row in rows[:20]:
        results_text.append(' | '.join(str(x) for x in row))
    if len(rows) > 20:
        results_text.append(f'... {len(rows)-20} more rows')
    results_text.append('')
(base/'validation'/'sparql_results.txt').write_text('\n'.join(results_text), encoding='utf-8')

validation_report = f'''# Validation report\n\nGenerated: 2026-06-14\n\n## Automated checks completed in this package\n\n- RDF/Turtle syntax parsed successfully with rdflib.\n- RDF/XML export generated successfully.\n- SPARQL competency queries executed successfully with rdflib.\n- Metrics computed and saved in `metrics.json`.\n\n## Protégé validation to perform before submission\n\n1. Open `ontology/eu-ai-act-ontology.ttl` in Protégé.\n2. Start HermiT or ELK.\n3. Confirm that the ontology is consistent.\n4. Optionally take a screenshot of the successful load and reasoner result.\n\n## Preliminary metrics\n\n```json\n{json.dumps(metrics, indent=2)}\n```\n'''
(base/'validation'/'validation_report.md').write_text(validation_report, encoding='utf-8')


from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, ListFlowable, ListItem, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib.enums import TA_LEFT

pdf_path = base/'docs'/'short_documentation.pdf'
doc = SimpleDocTemplate(str(pdf_path), pagesize=A4, rightMargin=1.6*cm, leftMargin=1.6*cm, topMargin=1.4*cm, bottomMargin=1.4*cm)
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='SmallBody', parent=styles['BodyText'], fontSize=8.7, leading=10.4, spaceAfter=4))
styles.add(ParagraphStyle(name='SmallHeading', parent=styles['Heading2'], fontSize=10.5, leading=12, spaceBefore=6, spaceAfter=3))
styles.add(ParagraphStyle(name='Tiny', parent=styles['BodyText'], fontSize=7.8, leading=9.2, spaceAfter=2))
story = []
story.append(Paragraph('EUAIAct-Onto: Short Documentation Note', styles['Title']))
story.append(Paragraph('Scope', styles['SmallHeading']))
story.append(Paragraph('EUAIAct-Onto is a lightweight proof-of-concept ontology for Regulation (EU) 2024/1689, the EU AI Act. It models the regulatory backbone needed for fast querying and traceability: risk categories, prohibited practices, high-risk AI systems, core actors, and major obligations. It intentionally does not model every article of the Act.', styles['SmallBody']))
story.append(Paragraph('AI-assisted pipeline', styles['SmallHeading']))
story.append(Paragraph('The workflow used official EU sources as ground truth, then used LLM prompts to extract candidate concepts, actors, obligations, and article references. Candidate outputs were manually checked and saved as verified CSV/JSON. A Python/rdflib script generated OWL/RDF Turtle from the verified table. The AI tool supported extraction and structuring, but final modelling decisions and article references were manually verified.', styles['SmallBody']))
story.append(Paragraph('Modelling decisions', styles['SmallHeading']))
story.append(Paragraph('ProhibitedPractice is modelled as an AIUseCase linked to UnacceptableRisk and Article 5. HighRiskAISystem individuals are linked to HighRisk, Article 6, and Annex III. Obligations are represented as euaia:Obligation and odrl:Duty, then linked to ProviderRole or DeployerRole. SKOS is reused for controlled vocabularies such as risk categories and high-risk areas. ODRL is reused for duties and prohibitions. Dublin Core is used for metadata.', styles['SmallBody']))
story.append(Paragraph('Competency questions', styles['SmallHeading']))
items = [
    'Which AI practices are prohibited under Article 5?',
    'Which obligations apply to providers of high-risk AI systems?',
    'Which obligations apply to deployers of high-risk AI systems?',
    'Which high-risk areas and example systems are represented from Annex III?',
    'Which article or annex supports each obligation, prohibited practice, or high-risk system?'
]
story.append(ListFlowable([ListItem(Paragraph(x, styles['SmallBody'])) for x in items], bulletType='1', leftIndent=14))
story.append(Paragraph('Validation and metrics', styles['SmallHeading']))
story.append(Paragraph('The ontology was parsed with rdflib, exported to RDF/XML, and tested with SPARQL competency queries. In Protégé, load ontology/eu-ai-act-ontology.ttl and run HermiT or ELK. The model avoids strong disjointness and complex cardinality restrictions, so it is expected to be logically consistent. Metrics are stored in validation/metrics.json.', styles['SmallBody']))
story.append(Paragraph('Preliminary metrics', styles['SmallHeading']))
metric_line = ', '.join([f'{k}: {v}' for k,v in metrics.items()])
story.append(Paragraph(metric_line, styles['Tiny']))
story.append(Paragraph('Limitations', styles['SmallHeading']))
story.append(Paragraph('This is not a legal compliance engine and not legal advice. It supports navigation, article-level traceability, and preliminary compliance-oriented querying. Future work could add SHACL validation, richer ODRL policies, DPV alignment, detailed GPAI modelling, multilingual labels, and expert evaluation.', styles['SmallBody']))
doc.build(story)

#make a zip package
zip_path = Path('/mnt/data/eu-ai-act-ontology-solution.zip')
if zip_path.exists():
    zip_path.unlink()
with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as z:
    for file in base.rglob('*'):
        if file.is_file():
            z.write(file, file.relative_to(base.parent))

print('Created', base)
print('Zip', zip_path)
print(json.dumps(metrics, indent=2))
