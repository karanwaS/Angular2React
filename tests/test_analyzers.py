from pathlib import Path

from code_migration_framework.analyzers import analyze_project


def test_analyze_project_detects_angular_entities(tmp_path: Path) -> None:
    app_dir = tmp_path / "angular-app"
    app_dir.mkdir()

    (app_dir / "package.json").write_text('{"dependencies": {"@angular/core": "^17.0.0"}}', encoding="utf-8")
    (app_dir / "app.component.ts").write_text(
        """
        import { Component } from '@angular/core';
        @Component({selector: 'app-root', templateUrl: './app.component.html'})
        export class AppComponent {}
        """,
        encoding="utf-8",
    )
    (app_dir / "data.service.ts").write_text(
        """
        import { Injectable } from '@angular/core';
        @Injectable()
        export class DataService {}
        """,
        encoding="utf-8",
    )
    (app_dir / "app.module.ts").write_text(
        """
        import { NgModule } from '@angular/core';
        @NgModule({})
        export class AppModule {}
        """,
        encoding="utf-8",
    )

    inventory = analyze_project(app_dir, (".ts", ".html", ".scss", ".css", ".json"))

    assert inventory.package_manager == "unknown"
    assert inventory.framework_version == "^17.0.0"
    assert len(inventory.components) == 1
    assert len(inventory.services) == 1
    assert len(inventory.modules) == 1
