# thesis_provenance_graph_ai



Setup:

Clone Repo

```
git clone https://github.com/ViktorSunden/thesis_provenance_graph_ai.git
```

Navigate to folder

Create virtual environment:

```
python -m venv .venv
```
Activate venv:

Linux/macOS:
```
source .venv/bin/activate
```

Windows:
```
.\.venv\Scripts\activate
```

Install dependencies:
```
pip install -r requirements.txt
```

Create .env file in project root:
```
OPENAI_API_KEY=your_key_here
```

To run example experiment:

```
python -m src.main --input 'data/test.json'
```

To view extra parameters:

```
python -m src.main --help
```