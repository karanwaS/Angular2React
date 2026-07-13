# Angular to React Migration Framework

This project is a LangGraph-based migration framework that helps automate the conversion of Angular applications into React applications.

## What it does

- Scans an Angular codebase and builds a structured project inventory
- Detects components, services, routes, modules, and shared state patterns
- Creates a migration plan for equivalent React files and folders
- Generates React code artifacts from the migration plan
- Runs validation checks and feeds failures back into the refinement loop
- Iterates until the generated output passes the configured quality gates

## Architecture

The workflow is organized as a LangGraph state machine:

1. `discover_project`
2. `analyze_project`
3. `map_to_react`
4. `generate_react_artifacts`
5. `validate_output`
6. `refine_output`
7. `finish`

The graph keeps the migration state explicit, which makes it easier to inspect, retry, and extend.

## Files

- `src/code_migration_framework/models.py` - typed state and analysis models
- `src/code_migration_framework/analyzers.py` - deterministic Angular project analysis
- `src/code_migration_framework/generators.py` - React artifact generation helpers
- `src/code_migration_framework/validators.py` - validation and static analysis hooks
- `src/code_migration_framework/graph.py` - LangGraph workflow
- `src/code_migration_framework/cli.py` - command-line entry point

## Usage

```bash
angular-react-migrate --source E:\Down\angular-todo-list-main\angular-todo-list-main --target E:\path\to\react-app --iterations 3
```

The framework is designed to be wired to an LLM provider for the planning and generation steps, while keeping the project inspection and validation logic deterministic.

## Azure OpenAI

You can place Azure OpenAI settings in a local `.env` file in the `outputs` folder:

```env
AZURE_OPENAI_API_KEY=your_key
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_VERSION=2024-06-01
AZURE_OPENAI_DEPLOYMENT_NAME=your-deployment
```

Then run the CLI as usual. The framework will read `.env`, build the Azure OpenAI client, and pass it into the migration workflow automatically.
