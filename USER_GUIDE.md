# MathFlow User Guide

This guide explains how to launch and use the Mathematical Expression
Analyzer desktop application.

## 1. Starting the application

1.  Open the project folder in VS Code or a terminal.

2.  Activate the project's Python virtual environment.

3.  Run:

    ``` powershell
    python main.py
    ```

4.  Wait for the MathFlow application window to open.

5.  Use the navigation sidebar to move between workspaces.

If the application does not launch, check that the required packages are
installed from `requirements.txt` and that the terminal is using the
intended Python environment.

## 2. Overview dashboard

The Overview page provides a summary of the application and saved
analysis activity.

### Dashboard metrics

-   **Total Analyses:** Number of records saved in analysis history.
-   **Successful:** Number of records marked successful.
-   **Failed:** Number of records marked failed.
-   **Success Rate:** Percentage of successful records among all saved
    records.

The metrics are calculated from the persistent analysis history. They
are not fixed demonstration numbers.

### Seven-day activity chart

The chart summarizes how many analysis records were saved on each of the
most recent seven calendar days. Days without recorded activity appear
with a zero value.

### Refresh

Select **Refresh** to reload the statistics and chart from the saved
history. If a new analysis has been completed in another workspace,
refresh the dashboard to display the updated values.

## 3. Expression Analyzer

Use this workspace to submit a mathematical expression to the integrated
analysis workflow.

1.  Open **Expression Analyzer** from the navigation sidebar or
    dashboard workspace card.
2.  Enter an expression using the operators and syntax supported by the
    application.
3.  Start the analysis using the workspace's analysis control.
4.  Review the returned result or error information.
5.  Inspect the available stage output to understand how the expression
    was processed.

The integrated workflow connects numeric recognition and compiler
processing. The exact accepted syntax is determined by the implemented
lexer, parser, and semantic analyzer.

For testing, begin with simple expressions and then try more complex
valid expressions. Also test malformed input to observe how the
application reports errors.

## 4. Automata Lab

The Automata Lab demonstrates numeric recognition through
formal-language techniques.

Depending on the selected view, use it to inspect: - Numeric pattern
recognition. - Regular-expression recognition. - Number-recognition
NFA. - DFA produced through subset construction. - Automata states and
transitions. - Recognition and execution reports.

Try valid and invalid numeric strings to compare how the recognizers
respond. The automata workspace is intended to make the relationship
between regular expressions, NFAs, and DFAs observable.

## 5. NFA / DFA exploration

Use the NFA / DFA workspace to study automaton structure and behavior.

Review the available states, alphabet, transitions, accepting states,
and conversion information. When testing an input, observe how the
automaton processes the symbols and whether the input is accepted.

The subset-construction process illustrates how a deterministic
automaton can be derived from a nondeterministic one.

## 6. Lexer

The Lexer workspace demonstrates lexical analysis.

A lexer reads expression text and classifies character sequences into
tokens. Use it to inspect token output and identify how numbers,
operators, parentheses, and other supported symbols are recognized.

When an expression is invalid, examine the reported lexical error and
its location or context, where provided by the interface.

## 7. Parser and AST

The Parser & AST workspace demonstrates syntax analysis.

The parser consumes tokens and checks whether they form a valid
expression according to the grammar implemented in the project. A
successful parse produces an Abstract Syntax Tree (AST).

Use the workspace to inspect the tree structure and understand how
operators and operands are organized. The AST is the structured
representation used by later compiler stages.

## 8. Semantic Analysis

Semantic analysis checks the parsed expression beyond basic grammatical
correctness.

Use this workspace to inspect semantic validation results and any errors
reported by the analyzer. A syntactically valid expression may still
fail a semantic rule, so this stage is distinct from lexical and syntax
analysis.

## 9. Intermediate Code

The Intermediate Code workspace displays the intermediate representation
generated from a valid expression.

The project uses a three-address-code-style representation. Review the
generated instructions to understand how a complex expression is broken
into simpler operations.

## 10. Optimization

The Optimization workspace demonstrates the project's intermediate-code
optimization stage.

Compare the available original and optimized instructions. The purpose
of this stage is to show how an intermediate representation can be
improved while preserving the expression's intended result.

The optimizations available are limited to those implemented in the
project.

## 11. Evaluation

The Evaluation workspace demonstrates expression execution and result
calculation.

Use it to inspect the evaluated result for a valid expression and the
error information for an expression that cannot be evaluated. Evaluation
is part of the compiler workflow and should be considered together with
lexical, syntax, and semantic validation.

## 12. Analysis History

Analysis History provides access to saved analysis records.

Use this workspace to: - Browse previously saved analyses. - Search
records using the available search field. - Select a record to inspect
its details. - Review its timestamp, expression, status, result, errors,
and metadata where available. - Delete a selected record or clear the
history if those controls are provided.

Deleting or clearing history affects the local saved records. Export
important records before clearing them if you need to retain a copy.

## 13. Reports

The Reports workspace presents a report-oriented view of saved analysis
data.

### Report statistics

The report summary includes: - Total records. - Successful records. -
Failed records. - Success rate.

### Filtering

Use the available status filter to display all records or only
successful or failed records.

### Export formats

-   **JSON:** Use when you need structured data for another program or
    further processing.
-   **CSV:** Use when you want a table that can be opened in spreadsheet
    software.
-   **HTML:** Use when you want a formatted report that can be opened in
    a web browser.

Choose an export location in the save dialog. If you cancel the dialog,
no export should be created.

## 14. Understanding errors

Errors can arise at different stages:

-   **Lexical error:** The input contains a character or token that the
    lexer cannot recognize.
-   **Syntax error:** The token sequence does not match the grammar.
-   **Semantic error:** The parsed structure violates a semantic rule.
-   **Evaluation error:** The expression cannot be evaluated under the
    application's rules.

When an error occurs, read the stage and message shown by the
application. Correct the expression and run it again.

## 15. Suggested demonstration sequence

For a university presentation or project demonstration:

1.  Open the Overview dashboard and explain the live metrics.
2.  Analyze a simple valid mathematical expression.
3.  Show its tokens in the Lexer workspace.
4.  Show the AST in Parser & AST.
5.  Explain the semantic validation.
6.  Display the generated intermediate code.
7.  Show the optimization output.
8.  Display the evaluated result.
9.  Open Automata Lab and explain numeric recognition using the regular
    expression, NFA, and DFA.
10. Open Analysis History to show that the analysis was saved.
11. Open Reports and export a JSON, CSV, or HTML report.
12. Return to Overview, refresh, and show the updated metrics and
    seven-day activity chart.

## 16. Data preservation

The application stores analysis history locally. Keep a backup of the
configured history file if you need to preserve records between
installations or when transferring the project to another computer.

Report exports are separate copies of the data at the time the export is
generated. Creating an export does not replace the application's saved
history.
