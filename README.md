# LLM-Based Relationship Inference for Industrial Data

## Overview

This project investigates the use of large language models (LLMs) to infer relationships between entities represented in heterogeneous industrial data documents, such as JSON and XML files. The inferred relationships are represented as RDF triples and stored in a knowledge graph, together with provenance information linking them to their source data.

The implementation supports experiments involving different data chunking strategies, candidate-pair selection methods, and LLM configurations. The inferred relationships are evaluated against a predefined ground-truth dataset.

## System Architecture

### Pipeline Overview

The main processing pipeline consists of the following stages:

1. **Document loading:** Load the input industrial data documents.
2. **Entity registry creation:** Create registries for identifying entities and retaining their source information.
3. **Chunk creation:** Divide documents into chunks according to the selected chunking strategy.
4. **Candidate-pair selection:** Select pairs of chunks from different documents for comparison.
5. **LLM inference:** Use an LLM to infer relationships between entities in the selected chunks.
6. **Response parsing and entity resolution:** Parse the LLM responses and resolve inferred entity identifiers to their corresponding source entities.
7. **Relationship post-processing:** Process source-level relationships and derive the relationships required for graph construction.
8. **Knowledge graph construction:** Represent the resulting relationships as RDF triples and retain provenance information.
9. **Evaluation:** Compare inferred relationships against the ground truth using the selected evaluation metrics.
## Project Structure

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

**Windows:**
```powershell
.\.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the OpenAI API key

Create a `.env` file in the project root containing:

```dotenv
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=your_model_here
```
Replace `your_model_here` with your prefered OpenAI API model.
Replace `your_key_here` with your OpenAI API key. Do not commit the `.env` file or expose your API key.

## Running the Pipeline

### View available options and parameters

```bash
python -m src.main --help
```

## Pipeline Components

### Document Loading and Parsing

### Entity Registries

### Chunking Strategies

### Candidate-Pair Selection

### LLM-Based Relationship Inference

### Response Parsing and Entity Resolution

### Relationship Post-Processing

### RDF Knowledge Graph Construction

## Experiments and Evaluation

### Experiment Configuration

### Ground Truth

### Evaluation Metrics

### Reproducing Experiments


## Supported Data and Limitations

- **JSON:** Root-level primitive values and root-level arrays are not supported.
- **XML:** Namespaces and mixed content are not fully supported.
- **Document identification:** Documents are identified by filename, so filenames must be unique within an experiment.
- **Predicate coverage:** Inferred relationships are restricted to a predefined set of predicates.
- **LLM dependence:** Results may vary with the model, prompt, and model version.
- **API support:** The implementation supports OpenAI API models; other API providers are not currently integrated.
- **Candidate selection:** Similarity-based filtering may exclude relevant pairs or retain weakly related pairs.
- **Graph representation:** Relationships are primarily represented between root entities, which limits the granularity of direct graph queries.
- **Incremental processing:** Updating or re-evaluating relationships when source documents change is not fully implemented.

## Future Improvements

Potential implementations include:
- Supporting additional JSON and XML structures, as well as other file formats.
- Improving document identification with persistent unique identifiers.
- Exploring alternative candidate-pair selection methods.
- Extending the predicate vocabulary where necessary.
- Supporting hybrid root-level and property-level graph representations.
- Integrating the knowledge graph with real industrial documents using entity registries and source systems.
- Implementing incremental updates when source documents change or are added.
- Supporting additional LLM API providers.

## License