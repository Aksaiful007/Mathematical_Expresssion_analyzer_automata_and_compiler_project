# MathFlow --- Mathematical Expression Analyzer

A desktop application that demonstrates how **Automata Theory** and
**Compiler Design** work together to analyze mathematical expressions.
MathFlow combines a custom automata engine, a multi-stage compiler
pipeline, persistent analysis history, reports, and a CustomTkinter
graphical interface.

## Project at a glance

-   **Project:** Mathematical Expression Analyzer Using Automata Theory
    and Compiler Design
-   **Application name:** MathFlow
-   **Version:** 1.0.0
-   **Platform:** Desktop (developed for Windows)
-   **Language:** Python
-   **GUI:** CustomTkinter
-   **Visualization:** Matplotlib-based activity chart and project
    visualizers
-   **Persistence:** Local JSON-backed analysis history
-   **Academic focus:** Automata Theory and Compiler Design

## What the application does

MathFlow accepts mathematical expressions and processes them through a
connected analysis workflow. It demonstrates how an input can be
recognized, tokenized, parsed into a structured representation,
semantically checked, converted into intermediate code, optimized, and
evaluated.

### Main capabilities

#### 1. Automata engine

-   Regular-expression-based numeric recognition.
-   Number-recognition NFA construction.
-   NFA-to-DFA conversion using subset construction.
-   DFA recognition and transition processing.
-   Automata structure and execution reports.

#### 2. Compiler pipeline

-   Lexical analysis and token generation.
-   Syntax analysis and Abstract Syntax Tree (AST) construction.
-   Semantic validation of the AST.
-   Three-address-code / intermediate-code generation.
-   Intermediate-code optimization.
-   Expression evaluation.
-   Pipeline integration and error reporting.

#### 3. Graphical workspaces

The desktop interface brings the project's core functions into dedicated
workspaces, including: - Overview dashboard. - Expression Analyzer. -
Automata Lab. - NFA / DFA exploration. - Lexer. - Parser and AST. -
Semantic Analysis. - Intermediate Code. - Optimization. - Evaluation. -
Analysis History. - Reports.

#### 4. History and reporting

-   Saves analysis records locally.
-   Keeps successful and failed analysis records.
-   Displays saved records and their details.
-   Provides history statistics.
-   Filters report data by status.
-   Exports reports as JSON, CSV, and standalone HTML.

#### 5. Dynamic dashboard

-   Shows total, successful, and failed analyses.
-   Calculates the success rate from saved history.
-   Plots analysis activity over the most recent seven days.
-   Refreshes metrics from the persistent history store.

## Architecture

The project is organized by responsibility. The following is a
high-level guide; individual filenames may evolve as the project is
maintained.

``` text
MathematicalExpressionAnalyzer/
│
├── automata/          # Alphabet, NFA, DFA, recognition and conversion
├── compiler/          # Lexer, parser, AST, semantics and compiler stages
├── core/              # Application services, history and report generation
├── integration/       # Integration of automata and compiler analysis
├── models/            # Shared data structures
├── storage/           # Persistent local storage
├── tests/             # Automated tests
├── ui/                # CustomTkinter application and workspaces
│   ├── components/    # Reusable cards, charts and visual components
│   └── theme/         # UI theme and colors
├── visualization/     # Automata, code, token and tree visualizations
├── data/              # Generated exports and local project data
├── main.py            # Application entry point
└── requirements.txt   # Python dependencies
```

### Processing flow

``` text
Mathematical Expression
          |
          v
   Numeric Recognition
   (Regex / NFA / DFA)
          |
          v
     Lexical Analysis
          |
          v
     Syntax Analysis
          |
          v
       AST Creation
          |
          v
    Semantic Analysis
          |
          v
 Intermediate Code (TAC)
          |
          v
      Optimization
          |
          v
      Evaluation
          |
          v
   Result / Error Report
          |
          v
    Persistent History
          |
          +------> Dashboard
          |
          +------> Reports / Exports
```

The automata engine demonstrates formal-language recognition, while the
compiler pipeline performs the structured interpretation and evaluation
of expressions. The integrated analyzer connects these two areas into
one application workflow.

## Requirements

-   Python installed on the computer.
-   Dependencies listed in `requirements.txt`.
-   A desktop environment capable of running Tkinter/CustomTkinter.
-   Matplotlib is used by the dashboard activity chart.

The project has been developed and tested in a Windows environment.
Other operating systems may require platform-specific setup for Python
GUI dependencies.

## Installation

Open PowerShell or a terminal in the project directory.

### 1. Create and activate a virtual environment

``` powershell
python -m venv .venv
```

Windows PowerShell:

``` powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks script activation, use the activation method
appropriate to your terminal, or run the environment's Python executable
directly.

### 2. Install dependencies

``` powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Launch the application

``` powershell
python main.py
```

## Running the tests

Run the project's automated test suite from the project root:

``` powershell
python -m unittest discover -s tests -v
```

Validation on the submitted project copy: **302 tests passed** with
Python 3.13 using `py -3.13 -m unittest discover -s tests -v`. The test
count can change as tests are added or updated.

To check Python syntax for a particular module:

``` powershell
python -m py_compile path\to\module.py
```

## Local data and exports

Analysis history is stored locally using the project's configured
history storage. The configured history filename is
`analysis_history.json`. Report exports can be saved as:

-   `.json` --- structured report data.
-   `.csv` --- tabular records suitable for spreadsheet software.
-   `.html` --- formatted report that can be opened in a web browser.

Keep a backup of the local history file if analysis records need to be
preserved when moving or reinstalling the project. Do not commit
personal or sensitive analysis data to a public repository.

## Typical workflow

1.  Launch MathFlow with `python main.py`.
2.  Open **Expression Analyzer**.
3.  Enter a mathematical expression and run the analysis.
4.  Inspect the analysis result and the relevant compiler stages.
5.  Explore numeric recognition in **Automata Lab** or inspect
    individual stages in their workspaces.
6.  Open **Analysis History** to review saved analyses.
7.  Open **Reports** to view statistics and export records.
8.  Return to **Overview** and refresh the dashboard to see updated
    metrics and recent activity.

## Academic concepts demonstrated

  Concept                       Demonstration in MathFlow
  ----------------------------- ---------------------------------------------------
  Alphabet and symbols          Classification of expression characters
  Regular expressions           Numeric pattern recognition
  NFA                           Number-recognition automaton
  DFA                           Deterministic recognition after conversion
  Subset construction           NFA-to-DFA conversion
  Lexical analysis              Conversion of source text into tokens
  Parsing                       Syntax validation and AST construction
  Abstract Syntax Tree          Hierarchical representation of an expression
  Semantic analysis             Validation of expression meaning and structure
  Intermediate representation   Three-address code generation
  Optimization                  Improvement of intermediate instructions
  Evaluation                    Computation of the final expression value
  Error handling                Reporting invalid input and stage-specific errors

## Limitations and scope

-   MathFlow is an educational project, not a general-purpose symbolic
    mathematics system.
-   Its accepted expression syntax is defined by the implemented lexer,
    parser, and semantic rules.
-   Analysis history is local to the installation unless the user
    manually transfers the data file.
-   The dashboard's activity chart summarizes saved analysis records; it
    is not a live monitoring service.
-   The application does not depend on a government, cloud, or external
    mathematical computation service.

## Project status

The core automata and compiler implementation, desktop workspaces,
persistent analysis history, report generation, and dynamic dashboard
have been integrated and tested during development. Perform the complete
test suite and a final manual GUI check on the exact copy being
submitted.

## License

Add the license required by your university or project team before
publishing or redistributing this project.
