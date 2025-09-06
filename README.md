# Agentic Knowledge Graph Constructor

A fully functional AI-powered system that automatically constructs knowledge graphs from your data using intelligent agents. This system analyzes your data files, understands your goals, and builds comprehensive knowledge graphs in Neo4j.

## 🚀 Features

- **Intelligent Agent Pipeline**: Multi-agent system that handles the entire knowledge graph construction process
- **Automatic Schema Discovery**: AI agents analyze your data and propose optimal graph schemas
- **Structured & Unstructured Data**: Supports both CSV files and unstructured text/markdown files
- **Interactive Workflow**: Conversational interface that guides you through the process
- **Neo4j Integration**: Direct integration with Neo4j for robust graph storage
- **Flexible Architecture**: Modular design allows for easy customization and extension

## 🏗️ Architecture

The system consists of five specialized AI agents:

1. **User Intent Agent**: Understands your knowledge graph goals and requirements
2. **File Suggestion Agent**: Analyzes available data files and suggests relevant ones
3. **Schema Proposal Agent**: Creates construction plans for nodes and relationships
4. **KG Construction Agent**: Executes the plan and builds the knowledge graph
5. **Unstructured Schema Agent**: Processes unstructured data like markdown files

## 📁 Project Structure

```
agentic_graph_constructor/
├── data/                          # Your data files
│   ├── assemblies.csv
│   ├── parts.csv
│   ├── products.csv
│   ├── suppliers.csv
│   └── product_reviews/           # Markdown files
│
├── src/
│   ├── agents/                    # AI agent implementations
│   │   ├── user_intent.py
│   │   ├── file_suggestion.py
│   │   ├── schema_proposal.py
│   │   ├── kg_construction.py
│   │   └── unstructured_schema.py
│   │
│   ├── tools/                     # Agent tools and utilities
│   │   ├── state_management.py
│   │   ├── file_system.py
│   │   └── graph_construction.py
│   │
│   ├── core/                      # Core infrastructure
│   │   ├── agent_caller.py
│   │   ├── llm_clients.py
│   │   └── graph_db.py
│   │
│   ├── pipeline/
│   │   └── orchestrator.py        # Main workflow coordinator
│   │
│   └── config.py                  # Configuration management
│
├── main.py                        # Main entry point
├── requirements.txt               # Dependencies
└── README.md                      # This file
```

## 🛠️ Setup

# Prerequisites

- Python 3.8+
- Neo4j Database (local or cloud)
- OpenAI API key or other LLM provider

## Installation

1. **Clone or download the project**
   ```bash
   cd agentic_graph_constructor
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   Create a `.env` file in the project root:
   ```env
   # LLM Configuration
   OPENAI_API_KEY=your_openai_api_key_here
   MODEL_NAME=gpt-4
   
   # Neo4j Configuration
   NEO4J_URI=bolt://localhost:7687
   NEO4J_USERNAME=neo4j
   NEO4J_PASSWORD=your_neo4j_password
   NEO4J_DATABASE=neo4j
   
   # Data Configuration
   DATA_DIR=./data
   NEO4J_IMPORT_DIR=./data
   ```

4. **Start Neo4j**
   Make sure your Neo4j database is running and accessible.

5. **Add your data files**
   Place your CSV files in the `data/` directory.

## 🎯 Usage

## Interactive Mode (Recommended)

Run the system in interactive mode for a guided experience:

```bash
python main.py
```

The system will:
1. Ask about your knowledge graph goals
2. Analyze your data files
3. Propose a schema
4. Build the knowledge graph
5. Process any unstructured data

## Command Line Options

**Run specific steps:**
```bash
# Define user intent
python main.py --step user_intent --input "I want to build a product catalog knowledge graph"

# Get file suggestions
python main.py --step file_suggestion --input "Analyze my data files"

# Create schema proposal
python main.py --step schema_proposal --input "Create a construction plan"

# Build the knowledge graph
python main.py --step kg_construction --input "Execute the construction plan"

# Process unstructured data
python main.py --step unstructured_processing --input "Process markdown files"
```

**Check status:**
```bash
python main.py --status
```

**Show configuration:**
```bash
python main.py --config
```

**Reset pipeline:**
```bash
python main.py --reset
```

## 📊 Data Requirements

## Structured Data (CSV)
- Place CSV files in the `data/` directory
- Ensure files have clear column headers
- Include unique identifiers for entities
- Foreign key relationships will be automatically detected

## Unstructured Data
- Markdown files in `data/product_reviews/` or similar subdirectories
- Text files with meaningful content
- The system will extract entities and relationships automatically

## 🔧 Configuration

The system is configured through environment variables and the `config.py` file:

- **LLM Settings**: Configure your preferred language model
- **Neo4j Settings**: Database connection parameters
- **Data Paths**: Customize data directory locations
- **Agent Behavior**: Modify agent instructions and tools

## 🤖 Agent Details

# User Intent Agent
- Understands your knowledge graph requirements
- Asks clarifying questions about your domain
- Sets and approves user goals

# File Suggestion Agent
- Lists available data files
- Samples file content to understand structure
- Suggests relevant files for your use case

# Schema Proposal Agent
- Analyzes file structures and relationships
- Proposes node and relationship construction rules
- Creates comprehensive construction plans

# KG Construction Agent
- Creates database constraints
- Loads data according to the approved plan
- Builds nodes and relationships
- Provides construction statistics

# Unstructured Schema Agent
- Processes text and markdown files
- Extracts entities and relationships
- Creates document nodes and content relationships

## 🔍 Example Workflow

1. **Start the system**: `python main.py`
2. **Define your goal**: "I want to build a product catalog with supplier relationships"
3. **File analysis**: System analyzes `products.csv`, `suppliers.csv`, etc.
4. **Schema creation**: Proposes Product and Supplier nodes with relationships
5. **Graph construction**: Builds the knowledge graph in Neo4j
6. **Unstructured processing**: Processes product reviews and documentation

## 🛡️ Error Handling

The system includes comprehensive error handling:
- Database connection validation
- File existence and format checking
- Agent execution monitoring
- Graceful failure recovery

## 🔮 Extensibility

The modular architecture allows for easy extension:
- Add new agent types in `src/agents/`
- Create custom tools in `src/tools/`
- Modify the pipeline in `src/pipeline/orchestrator.py`
- Add new data processors for different file formats

## 🤝 Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues for bugs and feature requests.

## 📞 Support
For questions and support, please open an issue in the project repository.