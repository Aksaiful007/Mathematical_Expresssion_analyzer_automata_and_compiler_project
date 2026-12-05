# MathFlow --- Project Summary

## Project title

**Mathematical Expression Analyzer Using Automata Theory and Compiler
Design**

## Short description

MathFlow is a Python desktop application that demonstrates how concepts
from Automata Theory and Compiler Design can be combined to recognize,
analyze, validate, transform, and evaluate mathematical expressions.

It combines a numeric-recognition automata engine with a multi-stage
compiler pipeline and presents the functionality through a CustomTkinter
graphical interface.

## Problem addressed

Students often study automata and compiler construction as separate
theoretical topics. MathFlow provides an integrated, interactive
application in which formal-language recognition and compiler stages can
be explored through mathematical expressions.

## Main objectives

1.  Demonstrate numeric recognition using regular expressions, NFAs, and
    DFAs.
2.  Implement a compiler-style workflow for mathematical expressions.
3.  Make intermediate stages visible and understandable through a
    desktop GUI.
4.  Provide structured error reporting.
5.  Persist analysis history for later review.
6.  Generate portable reports from saved analysis records.

## Technical implementation

-   **Programming language:** Python
-   **Desktop interface:** CustomTkinter
-   **Charting:** Matplotlib
-   **Data persistence:** Local JSON-backed history
-   **Automated testing:** Python `unittest` framework

## Core modules

### Automata engine

The automata component includes alphabet handling, numeric-pattern
recognition, NFA construction, DFA processing, subset construction, and
transition handling. It demonstrates how numeric strings can be
recognized using formal-language concepts.

### Compiler engine

The compiler component includes: - Lexer - Parser - AST nodes and
construction - Semantic analyzer - Intermediate-code /
three-address-code generation - Code optimizer - Expression evaluator -
Integrated compiler pipeline

### Integration layer

The integration layer connects automata-based recognition and compiler
processing into a coordinated analysis workflow.

### Application and data layer

The application includes: - CustomTkinter navigation and workspaces. -
Reusable UI components and visualizations. - Persistent analysis
history. - Report generation in JSON, CSV, and HTML. - A dynamic
dashboard based on saved analysis data.

## Completed application workspaces

-   Overview dashboard
-   Expression Analyzer
-   Automata Lab
-   NFA / DFA exploration
-   Lexer
-   Parser & AST
-   Semantic Analysis
-   Intermediate Code
-   Optimization
-   Evaluation
-   Analysis History
-   Reports

## Data workflow

An expression is submitted to the analysis workflow. The automata and
compiler components perform their respective recognition and processing
tasks. Results and errors are made available to the interface and saved
in local history. The dashboard and Reports workspace read that saved
history to calculate statistics and produce exports.

## Testing status

The backend test suite was previously reported as having **302 passing
tests**. The report generator was separately exercised with two saved
successful records and successfully generated JSON, CSV, and HTML files.
The Reports workspace was manually tested, and the Dashboard was
confirmed dynamic during the latest development session.

Before final submission, run the full test suite and record the final
result from the exact project copy being submitted.

## Academic significance

The project demonstrates practical implementation of: - Regular
languages and regular-expression recognition. - Nondeterministic and
deterministic finite automata. - NFA-to-DFA subset construction. -
Lexical analysis. - Grammar-based parsing. - Abstract Syntax Trees. -
Semantic validation. - Intermediate representations. - Code
optimization. - Expression evaluation. - Integration and error handling.

## Final outcome

MathFlow brings theoretical automata concepts and practical compiler
stages into one desktop application. It provides both an educational
view of internal processing and a usable workflow for analyzing
mathematical expressions, reviewing previous runs, and exporting
reports.
