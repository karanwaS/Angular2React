from __future__ import annotations

from pathlib import Path

from .models import MigrationState, ReactArtifact


def build_migration_map(state: MigrationState) -> dict:
    inventory = state.inventory
    if inventory is None:
        return {}

    migration_map = {
        "app_shell": "src/App.tsx",
        "routing": "src/routes.tsx" if inventory.routes else "src/App.tsx",
        "services": {},
        "components": {},
        "state": {},
    }

    for component in inventory.components:
        component_name = Path(component.path).stem.replace(".component", "")
        migration_map["components"][component.path] = f"src/components/{component_name}/{component_name}.tsx"

    for service in inventory.services:
        service_name = Path(service.path).stem.replace(".service", "")
        migration_map["services"][service.path] = f"src/services/{service_name}.ts"

    for state_file in inventory.state_files:
        state_name = Path(state_file.path).stem.replace(".store", "").replace(".state", "")
        migration_map["state"][state_file.path] = f"src/state/{state_name}.ts"

    return migration_map


def _ask_llm(state: MigrationState, prompt: str) -> str | None:
    client = state.config.llm_client
    if client is None:
        return None
    try:
        if hasattr(client, "invoke"):
            result = client.invoke(prompt)
            return str(result)
        if callable(client):
            return str(client(prompt))
    except Exception as exc:  # pragma: no cover - protects runtime migration flow
        state.logs.append(f"LLM request failed; using fallback generation: {exc}")
        return None
    return None


def _base_project_artifacts(inventory) -> list[ReactArtifact]:
    return [
        ReactArtifact(
            path="package.json",
            content="""{
  "name": "migrated-react-app",
  "private": true,
  "version": "0.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "tsc -b && vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "react": "^18.3.1",
    "react-dom": "^18.3.1"
  },
  "devDependencies": {
    "@types/react": "^18.3.3",
    "@types/react-dom": "^18.3.0",
    "@vitejs/plugin-react": "^4.3.1",
    "typescript": "^5.5.4",
    "vite": "^5.4.2"
  }
}
""",
            reason="Create a runnable Vite React app.",
        ),
        ReactArtifact(
            path="vite.config.ts",
            content="""import { defineConfig } from 'vite';\nimport react from '@vitejs/plugin-react';\n\nexport default defineConfig({\n  plugins: [react()],\n});\n""",
            reason="Configure Vite for React and TypeScript.",
        ),
        ReactArtifact(
            path="tsconfig.json",
            content="""{\n  \"compilerOptions\": {\n    \"target\": \"ES2020\",\n    \"useDefineForClassFields\": true,\n    \"lib\": [\"ES2020\", \"DOM\", \"DOM.Iterable\"],\n    \"allowJs\": false,\n    \"skipLibCheck\": true,\n    \"esModuleInterop\": true,\n    \"allowSyntheticDefaultImports\": true,\n    \"strict\": true,\n    \"forceConsistentCasingInFileNames\": true,\n    \"module\": \"ESNext\",\n    \"moduleResolution\": \"Node\",\n    \"resolveJsonModule\": true,\n    \"isolatedModules\": true,\n    \"noEmit\": true,\n    \"jsx\": \"react-jsx\"\n  },\n  \"include\": [\"src\"],\n  \"references\": [{ \"path\": \"./tsconfig.node.json\" }]\n}\n""",
            reason="Add TypeScript compiler settings for the generated app.",
        ),
        ReactArtifact(
            path="tsconfig.node.json",
            content="""{\n  \"compilerOptions\": {\n    \"composite\": true,\n    \"module\": \"ESNext\",\n    \"moduleResolution\": \"Node\",\n    \"allowSyntheticDefaultImports\": true\n  },\n  \"include\": [\"vite.config.ts\"]\n}\n""",
            reason="Allow Vite config to be type-checked.",
        ),
        ReactArtifact(
            path="index.html",
            content="""<!doctype html>\n<html lang=\"en\">\n  <head>\n    <meta charset=\"UTF-8\" />\n    <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\" />\n    <title>Migrated React App</title>\n  </head>\n  <body>\n    <div id=\"root\"></div>\n    <script type=\"module\" src=\"/src/main.tsx\"></script>\n  </body>\n</html>\n""",
            reason="Provide the app entry HTML for Vite.",
        ),
        ReactArtifact(
            path="src/vite-env.d.ts",
            content="""/// <reference types=\"vite/client\" />\n""",
            reason="Add Vite type declarations.",
        ),
        ReactArtifact(
            path="src/styles.css",
            content="""* {\n  box-sizing: border-box;\n}\n\n:root {\n  color-scheme: dark;\n  font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;\n  background:\n    radial-gradient(circle at top left, rgba(56, 189, 248, 0.28), transparent 28%),\n    radial-gradient(circle at top right, rgba(34, 197, 94, 0.2), transparent 24%),\n    linear-gradient(180deg, #09111f 0%, #0f172a 50%, #111827 100%);\n  color: #e5eefb;\n}\n\nhtml,\nbody,\n#root {\n  min-height: 100%;\n  margin: 0;\n}\n\nbody {\n  min-height: 100vh;\n}\n\nbutton,\ninput,\ntextarea,\nselect {\n  font: inherit;\n}\n\n.migration-app {\n  min-height: 100vh;\n  padding: 40px;\n}\n\n.migration-shell {\n  max-width: 1180px;\n  margin: 0 auto;\n}\n\n.hero {\n  display: grid;\n  gap: 18px;\n  padding: 32px;\n  border: 1px solid rgba(148, 163, 184, 0.2);\n  border-radius: 28px;\n  background: rgba(15, 23, 42, 0.78);\n  backdrop-filter: blur(18px);\n  box-shadow: 0 30px 80px rgba(15, 23, 42, 0.32);\n}\n\n.kicker {\n  letter-spacing: 0.16em;\n  text-transform: uppercase;\n  color: #7dd3fc;\n  font-size: 0.72rem;\n  margin: 0;\n}\n\n.hero h1 {\n  margin: 0;\n  font-size: clamp(2.2rem, 4vw, 4rem);\n  line-height: 1;\n}\n\n.hero p {\n  margin: 0;\n  max-width: 68ch;\n  color: #c7d2fe;\n  font-size: 1.05rem;\n  line-height: 1.7;\n}\n\n.summary-grid,\n.content-grid {\n  display: grid;\n  gap: 18px;\n  margin-top: 18px;\n}\n\n.summary-grid {\n  grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));\n}\n\n.summary-card,\n.panel {\n  border: 1px solid rgba(148, 163, 184, 0.18);\n  border-radius: 22px;\n  background: rgba(15, 23, 42, 0.66);\n  padding: 20px;\n}\n\n.summary-card strong {\n  display: block;\n  font-size: 2rem;\n  margin-bottom: 6px;\n}\n\n.summary-card span,\n.panel p,\n.panel li {\n  color: #cbd5e1;\n}\n\n.content-grid {\n  grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));\n}\n\n.panel h2,\n.panel h3 {\n  margin-top: 0;\n}\n\n.list {\n  display: grid;\n  gap: 12px;\n  padding: 0;\n  margin: 0;\n  list-style: none;\n}\n\n.list li {\n  padding: 14px 16px;\n  border-radius: 16px;\n  background: rgba(30, 41, 59, 0.7);\n  border: 1px solid rgba(148, 163, 184, 0.14);\n}\n\n.badge {\n  display: inline-flex;\n  align-items: center;\n  gap: 8px;\n  padding: 6px 12px;\n  border-radius: 999px;\n  background: rgba(14, 165, 233, 0.12);\n  color: #7dd3fc;\n  font-size: 0.82rem;\n}\n\n.muted {\n  color: #94a3b8;\n}\n\n@media (max-width: 720px) {\n  .migration-app {\n    padding: 16px;\n  }\n\n  .hero {\n    padding: 22px;\n  }\n}\n""",
            reason="Add a styled visual shell for the generated app.",
        ),
    ]


def generate_react_artifacts(state: MigrationState) -> list[ReactArtifact]:
    inventory = state.inventory
    if inventory is None:
        return []

    artifacts: list[ReactArtifact] = _base_project_artifacts(inventory)
    component_entries = [
        f"{{ name: {component.path.split('/')[-1].replace('.component.ts', '')!r}, path: {component.path!r}, purpose: {component.purpose!r} }}"
        for component in inventory.components
    ]
    service_entries = [
        f"{{ name: {service.path.split('/')[-1].replace('.service.ts', '')!r}, path: {service.path!r}, purpose: {service.purpose!r} }}"
        for service in inventory.services
    ]
    route_entries = [f"{route.path!r}" for route in inventory.routes]
    state_entries = [f"{state_file.path!r}" for state_file in inventory.state_files]

    app_content = [
        "import React from 'react';",
        "import './styles.css';",
        "",
        "const summary = {",
        f"  components: {len(inventory.components)},",
        f"  services: {len(inventory.services)},",
        f"  routes: {len(inventory.routes)},",
        f"  stateFiles: {len(inventory.state_files)},",
        "};",
        "",
        f"const components = [{', '.join(component_entries)}];" if component_entries else "const components = [];",
        f"const services = [{', '.join(service_entries)}];" if service_entries else "const services = [];",
        f"const routes = [{', '.join(route_entries)}];" if route_entries else "const routes = [];",
        f"const stateFiles = [{', '.join(state_entries)}];" if state_entries else "const stateFiles = [];",
        "",
        "export function App() {",
        "  return (",
        "    <main className=\"migration-app\">",
        "      <div className=\"migration-shell\">",
        "        <section className=\"hero\">",
        "          <p className=\"kicker\">Angular to React migration</p>",
        "          <h1>Migrated React App</h1>",
        "          <p>",
        "            This generated workspace mirrors the Angular app structure, shows the",
        "            discovered architecture, and provides a runnable React shell you can extend.",
        "          </p>",
        "          <div className=\"badge\">",
        "            {summary.components} components detected • {summary.services} services • {summary.routes} routes",
        "          </div>",
        "        </section>",
        "",
        "        <section className=\"summary-grid\">",
        "          <article className=\"summary-card\"><strong>{summary.components}</strong><span>Components</span></article>",
        "          <article className=\"summary-card\"><strong>{summary.services}</strong><span>Services</span></article>",
        "          <article className=\"summary-card\"><strong>{summary.routes}</strong><span>Routes</span></article>",
        "          <article className=\"summary-card\"><strong>{summary.stateFiles}</strong><span>State files</span></article>",
        "        </section>",
        "",
        "        <section className=\"content-grid\">",
        "          <article className=\"panel\">",
        "            <h2>Routes</h2>",
        "            <ul className=\"list\">",
        "              {routes.length > 0 ? routes.map((route) => <li key={route}>{route}</li>) : <li>No explicit route files were detected.</li>}",
        "            </ul>",
        "          </article>",
        "",
        "          <article className=\"panel\">",
        "            <h2>Components</h2>",
        "            <ul className=\"list\">",
        "              {components.length > 0 ? components.map((component) => (<li key={component.path}><strong>{component.name}</strong><div className=\"muted\">{component.purpose}</div><div className=\"muted\">{component.path}</div></li>)) : <li>No Angular components detected.</li>}",
        "            </ul>",
        "          </article>",
        "",
        "          <article className=\"panel\">",
        "            <h2>Services</h2>",
        "            <ul className=\"list\">",
        "              {services.length > 0 ? services.map((service) => (<li key={service.path}><strong>{service.name}</strong><div className=\"muted\">{service.purpose}</div><div className=\"muted\">{service.path}</div></li>)) : <li>No Angular services detected.</li>}",
        "            </ul>",
        "          </article>",
        "",
        "          <article className=\"panel\">",
        "            <h2>State</h2>",
        "            <ul className=\"list\">",
        "              {stateFiles.length > 0 ? stateFiles.map((file) => <li key={file}>{file}</li>) : <li>No shared state files detected.</li>}",
        "            </ul>",
        "          </article>",
        "        </section>",
        "      </div>",
        "    </main>",
        "  );",
        "}",
    ]

    artifacts.append(
        ReactArtifact(
            path="src/main.tsx",
            content="""import React from 'react';\nimport ReactDOM from 'react-dom/client';\nimport { App } from './App';\n\nReactDOM.createRoot(document.getElementById('root') as HTMLElement).render(\n  <React.StrictMode>\n    <App />\n  </React.StrictMode>\n);\n""",
            reason="Bootstrap the React application.",
        )
    )

    app_routes = "src/routes.tsx" if inventory.routes else None
    artifacts.append(
        ReactArtifact(
            path="src/App.tsx",
            content="\n".join(app_content) + "\n",
            reason="Replace Angular app shell with the React root component.",
        )
    )

    if inventory.routes:
        artifacts.append(
            ReactArtifact(
                path="src/routes.tsx",
                content="""import React from 'react';\nimport { App } from './App';\n\nexport function AppRoutes() {\n  return <App />;\n}\n""",
                reason="Route entry point now renders the migrated dashboard shell.",
            )
        )
    else:
        artifacts.append(
            ReactArtifact(
                path="src/routes.tsx",
                content="""export {};\n""",
                reason="Provide a safe no-op routes module when the Angular app does not expose routes.",
            )
        )

    for component in inventory.components:
        component_name = Path(component.path).stem.replace(".component", "")
        artifacts.append(
            ReactArtifact(
                path=f"src/components/{component_name}/{component_name}.tsx",
                content=f"""import React from 'react';\n\nexport function {component_name.title().replace('_', '')}() {{\n  return <div data-source=\"{component.path}\">Migrated from Angular component.</div>;\n}}\n""",
                reason=f"Migrate Angular component {component.path} to a React function component.",
            )
        )

    for service in inventory.services:
        service_name = Path(service.path).stem.replace(".service", "")
        artifacts.append(
            ReactArtifact(
                path=f"src/services/{service_name}.ts",
                content=f"""export class {service_name.title().replace('_', '')}Service {{\n  // Preserve the service contract and move framework-specific logic behind a React-friendly API.\n}}\n""",
                reason=f"Preserve service logic from {service.path}.",
            )
        )

    return artifacts


def materialize_artifacts(artifacts: list[ReactArtifact], target_dir: Path) -> None:
    for artifact in artifacts:
        destination = target_dir / artifact.path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(artifact.content, encoding="utf-8")
