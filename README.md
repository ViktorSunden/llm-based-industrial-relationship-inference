# LLM-Based Relationship Inference for Industrial Data

## Overview

This project investigates the use of large language models (LLMs) to infer relationships between entities represented in heterogeneous industrial data documents, specifically JSON and XML files.

Industrial data is often distributed across multiple documents, making it difficult to identify relationships between entities and connect information from different sources. This project explores how LLMs can be used to identify such relationships and represent them in a structured knowledge graph.

The implementation provides an experimental Python pipeline that processes input documents, identifies entities, selects candidate document segments and uses an LLM to infer relationships between entities. The resulting relationships are represented as RDF triples and associated with provenance information linking them to their source documents and entities.

The pipeline supports experiments with different chunking strategies, candidate-pair selection methods and LLM configurations. Inferred relationships are evaluated against a predefined ground-truth dataset.

## System Architecture

### Pipeline Overview

The main processing pipeline consists of the following stages:

1. **Document loading:** Load and parse the input industrial data documents.
2. **Entity registry creation:** Identify entities and create registries containing their identifiers and source information.
3. **Chunk creation:** Divide document content into chunks according to the selected chunking strategy.
4. **Candidate-pair selection:** Select pairs of chunks from different documents for comparison.
5. **LLM inference:** Submit selected chunk pairs to an LLM to infer relationships between their entities.
6. **Response parsing and entity resolution:** Parse LLM responses and resolve inferred entity references to their corresponding source entities.
7. **Relationship post-processing:** Process inferred relationships into representations suitable for graph construction.
8. **Knowledge graph construction:** Represent the resulting relationships as RDF triples and retain provenance information.
9. **Evaluation:** Compare inferred relationships against the ground truth using precision, recall and F1-score.

## Project Structure

The source code is organized into modules corresponding to the main pipeline stages and supporting functionality.

```text
src/
├── main.py
├── candidate_pairing/
├── chunking/
├── entity_registration/
├── evaluation/
├── experiment_pipeline/
├── knowledge_graph/
├── llm/
├── preprocessing/
├── relationship_postprocessing/
├── types/
└── utils/
```

| Module | Description |
|---|---|
| `candidate_pairing` | Candidate-pair selection and similarity matching |
| `chunking` | Document and entity-based chunking strategies |
| `entity_registration` | Entity identification and registry creation |
| `evaluation` | Evaluation of inferred relationships and candidate filtering |
| `experiment_pipeline` | Orchestration of the experiment pipeline |
| `knowledge_graph` | Knowledge graph construction, vocabulary and querying |
| `llm` | OpenAI API interaction and inference prompts |
| `preprocessing` | Document parsing and data normalization |
| `relationship_postprocessing` | Response parsing, relationship creation and resolution |
| `types` | Data structures and type definitions |
| `utils` | Configuration loading and supporting utilities |

## Setup

### Requirements

Python 3.11 (stable release; tested with Python 3.11.5 and 3.11.18)

OpenAI API key

### 1. Clone the repository

```bash
git clone https://github.com/ViktorSunden/llm-based-industrial-relationship-inference.git
cd llm-based-industrial-relationship-inference
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate the virtual environment.

**Linux/macOS:**

```bash
source .venv/bin/activate
```

**Windows (PowerShell):**

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure the OpenAI API

Create a `.env` file in the project root:

```dotenv
OPENAI_API_KEY="your_api_key_here"
OPENAI_MODEL="your_model_here"
```

Replace the placeholder values with your OpenAI API key and the model you intend to use.

**API usage and costs:** Running experiments sends requests to the OpenAI API. These requests may incur costs depending on the selected model and the amount of input and output tokens. Check the current OpenAI API pricing before running the experiments, particularly when reproducing all five runs for each configuration.

Do not commit the `.env` file or expose your API key.

## Running the Pipeline

The project provides a command-line interface for running experiments and generating entity registries and ground-truth knowledge graphs.

To view the available commands and arguments:

```bash
python -m src.main --help
```

### Run an experiment

An experiment requires input documents and an experiment configuration file.

```bash
python -m src.main experiment \
    --input_dir data/experiment_documents \
    --config_file data/experiment_configs/window5.json \
    --run_no 1
```

Alternatively, individual input files can be specified using `--input_files`:

```bash
python -m src.main experiment \
    --input_files path/to/document1.json path/to/document2.json \
    --config_file data/experiment_configs/window5.json \
    --run_no 1
```

Replace the example paths with the actual input document paths.

Experiment outputs are stored in separate directories under `results/`, identified by their run number. These directories contain intermediate processing results, knowledge graphs, evaluation results and terminal logs. 

The final evaluation results is stored in:
`results/run_(your_run_number)/evaluation_results/results.json`

**Note:** Each experiment run is identified by the run number specified with `--run_no`. Running an experiment with a run number that has already been used overwrites its previous output file. Use a unique run number for each run to preserve previous results.

### Generate entity registries

Entity registries can be generated separately:

```bash
python -m src.main entity_registry_generation \
    --input_dir data/experiment_documents
```

Alternatively, specific input files can be supplied using `--input_files`.

### Generate ground truth

The ground-truth generation command verifies a constructed ground-truth JSON file against the supplied source documents and predicate set, and creates its knowledge graph representation.

```bash
python -m src.main ground_truth_generation \
    --file_path data/experiment_ground_truth/experiment_gt.json \
    --input_dir data/experiment_documents \
    --predicate_path data/experiment_predicate_set/experiment_predicate.json
```

### Reproducing the Thesis Experiments

The experimental setup used in the thesis is included in the repository under `data/`, containing the input documents, experiment configurations, ground-truth definitions and predicate set.

The experiments use a synthetic industrial dataset consisting of five documents and 18 ground-truth relationships. Eight experiment configurations are compared, with each configuration evaluated over five independent runs.

To reproduce the experiments, run the following steps from the project root directory:

1. Generate entity registries using the command above.
2. Generate the ground-truth knowledge graph using the command above.
3. Run each of the eight experiment configurations in data/experiment_configs/ five times.

The experiment commands are listed in experiments_run.txt. These commands show one execution per configuration; to reproduce the full experimental setup, each configuration must be executed five times.

Assign a unique run number to every execution. For example, the 40 experiment runs can use run numbers 1–40. Reusing a run number overwrites its previous output.

The OpenAI API must be configured as described in the Setup section. The experiments used the OpenAI model gpt-5.1, so set OPENAI_MODEL="gpt-5.1" in the .env file. LLM inference may produce different results between runs.

## Configuration and Input Files

The pipeline uses configuration files and supporting input files to define experiment settings, reference relationships and the predicates used during relationship inference.

### Experiment Configuration

Each experiment is configured using a JSON file. The configuration specifies the chunking strategy, chunk size, candidate-pair selection settings, and paths to the ground-truth and predicate-set files.

The following example illustrates an entity-based chunking configuration with similarity matching enabled:

```json
{
    "chunking_strategy": "entity",
    "chunk_size": 5,
    "similarity_matching": true,
    "similarity_threshold": 0.74,
    "embedding_model": "baai/bge-small-en-v1.5",
    "ground_truth_path": "data/experiment_ground_truth/experiment_gt.ttl",
    "predicate_set_path": "data/experiment_predicate_set/experiment_predicate.json"
}
```

The configuration parameters are described below.

| Parameter | Description |
|---|---|
| `chunking_strategy` | Specifies the chunking strategy. Supported strategies are `window`, `fullwindow`, `entity` and `fullrootentity`. |
| `chunk_size` | Specifies the chunk size. Should be a positive integer for `window` and `entity`. Can be `null` for `fullwindow` and `fullrootentity`. |
| `similarity_matching` | Enables or disables similarity-based candidate-pair filtering. |
| `similarity_threshold` | Minimum similarity score required for candidate pairs to be retained. Must be a float between 0 and 1. Only relevant when similarity matching is enabled. |
| `embedding_model` | Specifies the embedding model used for similarity matching. The model must be compatible with the Python `sentence-transformers` package. |
| `ground_truth_path` | Path to the generated ground-truth knowledge graph in Turtle (`.ttl`) format, used for evaluation. |
| `predicate_set_path` | Path to the predicate-set JSON file defining the available relationship predicates. |

All parameters must be present in the configuration file. The chunk size and similarity threshold should be set according to the selected strategy and whether similarity matching is enabled.

### Input Documents and Entity Registries

The pipeline accepts JSON and XML documents as input. Each document must have a unique filename within the experiment and contain entities that can be identified by the entity-identification and registration components.

During preprocessing, documents are parsed and used to generate entity registries. These registries provide structured representations of the identified entities and their associated information. They are subsequently used during chunk creation, candidate-pair selection, relationship inference and entity resolution.

When using a new dataset, place the input JSON and XML files in your chosen location. The pipeline supports both individual file paths and a directory containing multiple input files. Generate the corresponding entity registries and ground-truth knowledge graph before running experiments. Depending on the document structure, adjustments to the preprocessing or entity-identification logic may be required.

**Example source documents:**

**JSON Example:**

```json
{
    "assetAdministrationShells": [
        {
            "assetAdministrationShell": {
                "idShort": "OxygenPressureTransmitter",
                "assetInformation": {
                    "globalAssetId": "urn:example:asset:PT-201"
                },
                "submodels": [
                    {
                        "idShort": "Identification",
                        "elements": [
                            {"idShort": "EquipmentID", "value": "PT-201"},
                            {"idShort": "EquipmentType", "value": "PressureTransmitter"}
                        ]
                    },
                    {
                        "idShort": "InstallationData",
                        "elements": [
                            {"idShort": "Location", "value": "CentralUtilityRoom"},
                            {"idShort": "ConnectedEquipment", "value": "MGN-201"}
                        ]
                    }
                ]
            }
        }
    ]
}
```

**XML Example:**

```xml
<EquipmentInformation>
    <Equipment>
        <ID>MGN-201</ID>
        <Name>Medical Oxygen Distribution Manifold</Name>
        <EquipmentClass>MedicalGasDistributionManifold</EquipmentClass>
        <Location>CentralUtilityRoom</Location>
        <Status>Operational</Status>
    </Equipment>
</EquipmentInformation>
```

Example registered entities:

After preprocessing, the documents are converted into entity registries. The following examples show how the two entities from the source documents are represented in their respective registries.

JSON document – Oxygen Pressure Transmitter:

```json
{
    "entity_id": "assetAdministrationShells[0].assetAdministrationShell",
    "root_entity_id": "assetAdministrationShells[0].assetAdministrationShell",
    "parent_entity_id": null,
    "attributes": [
        {
            "name": "idShort",
            "value": "OxygenPressureTransmitter"
        }
    ]
}
```

XML document – Medical Oxygen Distribution Manifold:

```json
{
    "entity_id": "EquipmentInformation.Equipment",
    "root_entity_id": "EquipmentInformation.Equipment",
    "parent_entity_id": null,
    "attributes": [
        {
            "name": "ID",
            "value": "MGN-201"
        },
        {
            "name": "Name",
            "value": "Medical Oxygen Distribution Manifold"
        },
        {
            "name": "EquipmentClass",
            "value": "MedicalGasDistributionManifold"
        },
        {
            "name": "Location",
            "value": "CentralUtilityRoom"
        },
        {
            "name": "Status",
            "value": "Operational"
        }
    ]
}
```

Each registered entity contains an identifier representing its location in the source document, a reference to its root entity, an optional parent entity, and a collection of extracted attributes. The entity identifiers represent the entity's location in the original document structure.

In this example, the JSON entity represents an oxygen pressure transmitter, while the XML entity represents the medical oxygen distribution manifold. Other entities and nested elements from the documents are also registered. These representations provide the structured information used by the pipeline during chunk creation, candidate-pair selection, and LLM-based relationship inference.

### Ground-Truth File

The ground-truth file defines the expected relationships between entities across the input documents. It is used during experiment evaluation to compare inferred relationships against a predefined set of known relationships.

The file is provided in JSON format and contains a `ground_truth_relationships` array, where each entry represents one relationship between two entities.

Example:

```json
{
    "ground_truth_relationships": [
        {
            "subject_entity": "EquipmentInformation.Equipment",
            "predicate": "located_in",
            "object_entity": "HospitalLocationInformation.Hospital",
            "subject_document": "oxygen_distribution_manifold.xml",
            "object_document": "hospital_locations.xml",
            "provenance": [
                {
                    "subject_source_entity": "EquipmentInformation.Equipment",
                    "object_source_entity": "HospitalLocationInformation.Hospital.Facilities.Location"
                }
            ]
        }
    ]
}
```

| Field | Description |
|---|---|
| `ground_truth_relationships` | Array containing the expected relationships between entities. |
| `subject_entity` | Entity registry identifier of the subject entity. |
| `predicate` | Relationship type connecting the subject and object entities. |
| `object_entity` | Entity registry identifier of the object entity. |
| `subject_document` | Filename of the document containing the subject entity. |
| `object_document` | Filename of the document containing the object entity. |
| `provenance` | Array describing the source entities that provide evidence for the relationship. |
| `subject_source_entity` | Entity path identifying the source information supporting the subject side of the relationship. |
| `object_source_entity` | Entity path identifying the source information supporting the object side of the relationship. |

The subject and object entity identifiers must correspond to entities available in the generated entity registries, else the ground truth generation will throw an error. 
Document filenames must correspond to the documents from which those entities originate.

A relationship can contain multiple provenance entries when several pieces of source information support it. Predicates should be consistent with the relationship types defined in the predicate-set file.

### Predicate-Set File

The predicate-set file defines the predicates that can be used to describe relationships between entities. These predicates provide the vocabulary used during relationship inference and graph construction.

The file is provided in JSON format and contains a `predicates` array. Each entry defines a predicate and whether it is symmetric.

Example:

```json
{
    "predicates": [
        {
            "name": "supplies",
            "symmetric": false
        },
        {
            "name": "has_maintenance_target",
            "symmetric": false
        },
        {
            "name": "connected_to",
            "symmetric": true
        },
        {
            "name": "located_in",
            "symmetric": false
        },
        {
            "name": "participates_in",
            "symmetric": false
        }
    ]
}
```

| Field | Description |
|---|---|
| `predicates` | Array containing the available relationship predicates. |
| `name` | Name identifying the predicate. |
| `symmetric` | Boolean indicating whether the predicate is symmetric. `true` means the relationship has no direction, while `false` means it is directed. |

The symmetry information is used during evaluation to account for the directionality of relationships. It is not included in the information provided to the LLM.

When adapting the pipeline to a new dataset, the predicate set should contain the relationship types relevant to that dataset.

## Pipeline Components

### Document Loading and Parsing

The pipeline supports JSON and XML documents. Input documents are parsed and transformed into an internal representation used by subsequent processing stages.

### Entity Registries

Entity registries identify entities within each document and retain information about their source locations. They are used to resolve entity references during inference and preserve the connection between inferred relationships and the original data.

### Chunking Strategies

The pipeline supports four chunking strategies:

- **Full-window:** Processes the full document content as a single chunk.
- **Window:** Divides document content into chunks using a window-based approach.
- **Full-root-entity:** Processes the full content associated with root entities.
- **Entity:** Creates chunks based on identified entities and their associated information.

The selected strategy and its parameters are specified in the experiment configuration.

### Candidate-Pair Selection

Candidate-pair selection determines which pairs of chunks are submitted for relationship inference. The pipeline can optionally use similarity-based matching to filter candidate pairs before they are passed to the LLM.

### LLM-Based Relationship Inference

Selected candidate pairs are submitted to an LLM through the OpenAI API. The model is prompted to identify relationships between entities using a predefined predicate vocabulary.

### Response Parsing and Entity Resolution

LLM responses are parsed into structured relationship representations. The resulting relationships are validated, duplicate and invalid responses are handled, and entity references are resolved against the entity registries.

### Relationship Post-Processing

Inferred relationships are processed and resolved into the representations required for knowledge graph construction. Source entities and provenance information are retained during this process.

### RDF Knowledge Graph Construction

The resulting relationships are represented as RDF triples using RDFLib. Provenance information is included to connect inferred relationships to their corresponding source entities and documents.

The implementation uses RDF graphs to represent relationships, but does not implement a complete ontology or domain-specific industrial knowledge model.

## Experiments and Evaluation

Inferred relationships are evaluated against the ground-truth relationships using the following metrics:

- **Precision:** The proportion of inferred relationships that match the ground truth.
- **Recall:** The proportion of ground-truth relationships that are successfully inferred.
- **F1-score:** The harmonic mean of precision and recall.

The evaluation identifies true positives, false positives and false negatives.

Candidate-pair filtering is also evaluated to investigate how many ground-truth relationships are affected when candidate pairs are removed.

## Supported Data and Limitations

The current implementation has several limitations:

- **JSON:** Root-level primitive values and root-level arrays are not supported.
- **XML:** XML namespaces and mixed content are not fully supported.
- **Document identification:** Documents are identified by filename, requiring filenames to be unique within an experiment.
- **Predicate coverage:** Relationship inference is limited to a predefined predicate set, which may not cover all relevant relationships in a given dataset.
- **LLM dependence:** Inference results may vary depending on the selected model, prompt and model version.
- **API support:** The implementation currently uses the OpenAI API and does not provide integration with other LLM providers.
- **Candidate selection:** Similarity-based filtering may exclude relevant candidate pairs or retain pairs that do not contain meaningful relationships.
- **Incremental processing:** The pipeline does not fully support updating existing results when source documents or their contents change. Consequently, entire experiments must be rerun to account for changes in the input data.
- **Knowledge graph representation and querying:** The knowledge graph represents relationships between root entities and retains links to their corresponding source entities through provenance records. However, individual source values are not represented as separate nodes or relationships in the knowledge graph. Consequently, graph querying is limited to the implemented root-entity and entity representations and does not support querying individual source values.

## Future Improvements

Several areas could be explored to address these limitations and further develop the pipeline:

- **Improved document parsing:** Extend support for JSON and XML structures, including root-level arrays, XML namespaces and mixed content.
- **Candidate selection:** Investigate alternative candidate-pair selection methods and improve similarity-based filtering to reduce the risk of excluding relevant pairs while limiting unnecessary LLM requests.
- **Knowledge graph representation and querying:** Extend the graph representation to include more granular relationships involving individual source entities and values. This could be complemented by querying capabilities that allow individual values and their relationships to be retrieved.
- **Chunking strategies and chunk sizes:** Explore additional chunking strategies and evaluate a wider range of chunk sizes to investigate how different segmentation approaches affect relationship inference.
- **Entity representations:** Investigate alternative entity representations adapted to different industrial data structures, potentially allowing the pipeline to handle different levels of entity nesting and document complexity more effectively.
- **Evaluation on real-world data:** Evaluate the pipeline using real industrial documents to investigate its applicability beyond the synthetic dataset used in this project.
- **Incremental processing:** Investigate mechanisms for updating the knowledge graph and re-evaluating affected relationships when source documents change, without having to rerun entire experiments.
- **LLM integration:** Explore support for additional LLM providers and compare their performance in the relationship inference task.

## License

This project is licensed under the MIT License. See the LICENSE file for the full license text.