# Epistemic Belief Revision and Classical Planning

This project contains a Python implementation of weighted epistemic belief
revision and planning algorithms, based on the paper *Algebraic Reasoning with
Uncertain Beliefs in BDI Agents*. The planning examples use a vacuum-world
problem.

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/charlesANC/jaamas_2026/blob/main/notebooks/CANPlus_Oplus_and_Planning.ipynb)

The Colab button opens the notebook from the repository's `main` branch. The
repository must be public and the notebook committed at that path for the link
to work.

## Project layout

- [`src/`](src/) contains the application modules:
  - [`epistemic.py`](src/epistemic.py) implements weighted belief tuples and
    sets, formula operations, and parsing helpers.
  - [`epistemic_action.py`](src/epistemic_action.py) defines planning actions
    and constructs them from string descriptions.
  - [`forward_planning.py`](src/forward_planning.py) implements depth-first and
    breadth-first forward plan search.
  - [`backward_planning.py`](src/backward_planning.py) implements regression
    (backward) plan search.
  - [`vacuum_world_problem.py`](src/vacuum_world_problem.py) defines the
    example problem, its initial and goal states, and available actions.
- [`tests/`](tests/) contains the `unittest` test suite.
- [`notebooks/CANPlus_Oplus_and_Planning.ipynb`](notebooks/CANPlus_Oplus_and_Planning.ipynb)
  is a runnable, self-contained notebook with a copy of the implementation,
  algorithm descriptions, and planning demonstrations. It is separate from the
  modules in `src/`, so code changes are not automatically reflected in the
  notebook.

## Requirements and setup

Python 3 and `pip` are required. The project's Python dependency is listed in
[`requirements.txt`](requirements.txt).

From the project root, create a virtual environment and install the
dependencies:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

For macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Running the tests

The tests use Python's built-in `unittest` framework. Set `PYTHONPATH` to `src`
so the modules can be imported by their module names.

PowerShell:

```powershell
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py" -v
```

macOS or Linux:

```bash
PYTHONPATH=src python -m unittest discover -s tests -p "test_*.py" -v
```

In VS Code, the workspace settings configure the source path and unittest
discovery. You can run the tests from the Testing view.

### Test coverage

- [`test_can_plus_tuple.py`](tests/test_can_plus_tuple.py) checks tuple
  construction, formula satisfiability and equivalence, weight operations,
  arithmetic, equality, and string representation.
- [`test_weighted_belief_base.py`](tests/test_weighted_belief_base.py) checks
  weighted-set construction and updates, tuple/set addition, Boolean set
  operations, and related edge cases.
- [`test_parse_weighted_belief_base.py`](tests/test_parse_weighted_belief_base.py)
  checks parsing valid weighted sets and rejecting malformed or invalid input.
- [`test_forward_search_dfs.py`](tests/test_forward_search_dfs.py) checks the
  expected plan produced by depth-first forward search.
- [`test_forward_search_bfs.py`](tests/test_forward_search_bfs.py) checks the
  expected plan produced by breadth-first forward search.
- [`test_backward_search_bfs.py`](tests/test_backward_search_bfs.py) exercises
  backward (regression) planning in the vacuum-world example.

## Running the notebook

Open the notebook in VS Code or Jupyter and run its cells in order. It uses
SymPy, which is installed by the setup instructions above. The notebook keeps
its own copy of the code; update it separately when changing the implementation
under `src/`.
