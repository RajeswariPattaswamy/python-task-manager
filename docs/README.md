---
description: "Documentation for the Python Task Manager command-line application."
---

# Python Task Manager

Welcome to the Python Task Manager documentation.

This project is a small, single-user command-line task manager built with Python's standard library. It demonstrates a maintainable separation between the task domain model, application logic, JSON persistence, and terminal interface.

## What you can do

- Create tasks with validated descriptions.
- View tasks and completion progress.
- Mark tasks complete or reopen them.
- Search tasks without case sensitivity.
- Delete individual tasks or clear completed tasks.
- Save tasks locally in a JSON file.

## Start here

- [Install and run the application](getting-started/installation.md)
- [Follow the quickstart](getting-started/quickstart.md)
- [Learn the command menu](user-guide.md)
- [Explore the architecture](architecture/overview.md)

## Project boundaries

The current default-branch implementation is a local CLI application. It does not provide a web service, authentication, multi-user access, cloud synchronization, or concurrent-write guarantees. The application has no third-party runtime dependencies and requires Python 3.11 or newer.

For development and testing instructions, see [Testing and development](development/testing.md).
