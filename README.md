# LLM-Based Relationship Inference for Industrial Data

## Overview

This project investigates the use of large language models (LLMs) to infer relationships between entities represented in heterogeneous industrial data documents, in JSON and XML files.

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
6. **Response parsing and entity resolution:** Parse and validate the LLM responses and resolve inferred entity references to their corresponding source entities.
7. **Relationship post-processing:** Process and resolve inferred relationships into representations suitable for graph construction.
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

### 1. Clone the repository

```bash
git clone https://github.com/ViktorSunden/thesis_provenance_graph_ai.git
cd thesis_provenance_graph_ai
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
pip install -r requirements.txt
```

### 4. Configure the OpenAI API

Create a `.env` file in the project root:

```dotenv
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=your_model_here
```

Replace the placeholder values with your OpenAI API key and the model you intend to use.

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
    --input_dir data/documents \
    --config_file config/experiment.json \
    --run_no 1
```

Alternatively, individual input files can be specified:

```bash
python -m src.main experiment \
    --input_files data/documents/motor_a.json data/documents/motor_b.json \
    --config_file config/experiment.json \
    --run_no 1
```

Experiment outputs are stored in separate directories under `results/`, identified by their run number. These directories contain intermediate processing results, knowledge graphs, evaluation results and terminal logs.

### Generate entity registries

Entity registries can be generated separately:

```bash
python -m src.main entity_registry_generation \
    --input_dir data/documents
```

Alternatively, specific input files can be supplied using `--input_files`.

### Generate ground truth

The ground-truth generation command verifies a constructed ground-truth JSON file against the supplied source documents and predicate set, and creates its knowledge graph representation.

```bash
python -m src.main ground_truth_generation \
    --file_path data/ground_truth/ground_truth.json \
    --input_dir data/documents \
    --predicate_path data/predicate_set/predicateV1.json
```

## Pipeline Components

### Document Loading and Parsing

The pipeline supports JSON and XML documents. Input documents are parsed and transformed into an internal representation used by the subsequent processing stages.

### Entity Registries

Entity registries identify entities within each document and retain information about their source locations. They are used to resolve entity references during inference and preserve the connection between inferred relationships and the original data.

### Chunking Strategies

The pipeline supports three chunking strategies:

- **Full:** Processes the full document content as a single chunk.
- **Window:** Divides document content into chunks using a window-based approach.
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

### Experiment Configuration

Experiments are configured using a JSON configuration file.

Example:

```json
{
    "chunking_strategy": "full",
    "chunk_size": 10,
    "similarity_matching": false,
    "similarity_threshold": 0.7,
    "ground_truth_path": "data/ground_truth/ground_truth.ttl",
    "predicate_set_path": "data/predicate_set/predicateV1.json"
}
```

The configuration specifies the chunking strategy, chunk size, candidate-pair selection settings, ground-truth graph path and predicate-set path.

### Ground Truth

The ground truth defines the expected relationships between entities across the input documents. It is supplied as a JSON file and converted into a knowledge graph representation for evaluation.

Each relationship specifies its subject entity, predicate, object entity, source documents and provenance information.

Ground-truth entities must correspond to entities identifiable in the supplied source documents.

### Evaluation Metrics

Inferred relationships are evaluated against the ground-truth relationships using the following metrics:

- **Precision:** The proportion of inferred relationships that match the ground truth.
- **Recall:** The proportion of ground-truth relationships that are successfully inferred.
- **F1-score:** The harmonic mean of precision and recall.

The evaluation identifies true positives, false positives and false negatives.

Candidate-pair filtering is also evaluated to investigate how many ground-truth relationships are affected when candidate pairs are removed.

### Reproducing Experiments

To reproduce an experiment, use the same input documents, ground-truth definitions, predicate set and experiment configuration.

The OpenAI model and its configuration should also be kept consistent when comparing results. However, LLM inference may be non-deterministic, meaning repeated runs can produce different results even when using the same configuration.

## Supported Data and Limitations

The current implementation has the following limitations:

- **JSON:** Root-level primitive values and root-level arrays are not supported.
- **XML:** Namespaces and mixed content are not fully supported.
- **Document identification:** Documents are identified by filename, so filenames must be unique within an experiment.
- **Predicate coverage:** Inferred relationships are restricted to a predefined set of predicates.
- **LLM dependence:** Results may vary depending on the model, prompt and model version.
- **API support:** The implementation currently supports the OpenAI API; other API providers are not integrated.
- **Candidate selection:** Similarity-based filtering may exclude relevant candidate pairs or retain weakly related pairs.
- **Graph representation:** Relationships are primarily represented between root entities, limiting the granularity of direct graph queries.
- **Incremental processing:** Updating or re-evaluating relationships when source documents change is not fully implemented.

## Future Improvements

Potential areas for further development include:

- Supporting additional JSON and XML structures, as well as other data formats.
- Improving document identification through persistent unique identifiers.
- Exploring alternative candidate-pair selection methods.
- Extending the predicate vocabulary where necessary.
- Supporting hybrid root-level and property-level graph representations.
- Evaluating the pipeline using real industrial documents and data sources.
- Implementing incremental updates when source documents change or are added.
- Supporting additional LLM API providers.

## License

No license has currently been specified for this project.