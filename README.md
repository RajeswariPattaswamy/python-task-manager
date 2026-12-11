# Java Task Manager

A small command-line task manager built with Java and Maven. It demonstrates how to separate a Java application into a domain model, business logic, persistence, and a command-line interface.

## What it does

- Add tasks with validated, trimmed titles.
- View a live progress dashboard and polished task list.
- Toggle tasks between active and complete.
- Search tasks by title.
- Delete individual tasks or clear all completed tasks.
- Persist task data as JSON.
- Load saved tasks when the application starts.
- Reject malformed task data and duplicate task IDs rather than silently accepting corrupt state.

## Run locally

Requires **Java 17 or newer** and **Maven 3.9 or newer**.

```bash
git clone https://github.com/RajeswariPattaswamy/python-task-manager.git
cd python-task-manager
mvn clean compile
mvn exec:java -Dexec.mainClass="com.example.taskmanager.App"
```

On Windows PowerShell, use the same Maven commands:

```powershell
mvn clean compile
mvn exec:java "-Dexec.mainClass=com.example.taskmanager.App"
```

The application stores data in `tasks.json` in the project directory. That personal runtime data file is excluded from version control.

## Run the tests

```bash
mvn test
```

Maven runs JUnit tests from `src/test/java`. GitHub Actions can run the suite on Java 17 and 21 for pushes to the main branch and pull requests targeting main.

## Architecture

```text
.
├── src/
│   ├── main/
│   │   └── java/
│   │       └── com/example/taskmanager/
│   │           ├── App.java
│   │           ├── cli/TaskCli.java
│   │           ├── model/Task.java
│   │           ├── service/TaskManager.java
│   │           └── storage/TaskStorage.java
│   └── test/
│       └── java/
│           └── com/example/taskmanager/
├── .github/
│   └── workflows/
│       └── tests.yml
├── pom.xml
└── tasks.json
```

The design keeps responsibilities distinct:

- **Model:** `Task` represents and validates an individual task.
- **Application logic:** `TaskManager` coordinates task operations and in-memory state.
- **Persistence:** `TaskStorage` reads and writes JSON.
- **Interface:** `TaskCli` handles input, menu selection, and user-facing output.

## Engineering concepts demonstrated

- Java packages and classes
- Object-oriented design and Java records or model classes
- Input and domain validation
- JSON serialization and file I/O
- Unit testing with JUnit
- Maven build and dependency management
- Continuous integration with GitHub Actions

## Current design trade-offs

This project intentionally favors a simple, dependency-free implementation over a production service architecture. Tasks are stored in a local JSON file, and task lookup / next-ID calculation scan the in-memory list. This is appropriate for a small single-user CLI, but it is not designed for concurrent writers, multi-user access, or large datasets.

Potential next steps include atomic file replacement, stronger persistence error handling, a repository interface, and integration tests around CLI behavior. These are intentionally presented as future work rather than existing capabilities.

## Project status

This is an educational project intended to demonstrate foundational Java application structure, testing, Maven builds, and maintainable separation of concerns.
