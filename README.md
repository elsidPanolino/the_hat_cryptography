# Install and Activate the Environment

## Create a Virtual Environment
```bash
python -m venv env
```

## Install Requirements
```bash
pip install -r requirements.txt
```

## Activate the Environment
```bash
.\env\Scripts\activate
```

---

# Files and Functions

## `process.py`
Includes encryption and decryption functions.  
Also includes subprocesses such as:
- `read`
- `write`
- `transform`
- `reverse_transform`

## `utils.py`
Functions for processing strings and binaries, including:
- Logical functions  
- Arithmetic functions  
- String and binary conversions  
- String and binary operations  

## `sort.py`
Sorts the hats, prioritizing the kite with the innermost coordinates.

## `main.py`
Uses various functions to encrypt and decrypt specific texts.

## `ui.py`
Encrypts and decrypts messages from the user through an interface.

## `data.py`
Contains a list of predetermined coordinates of the tessellated hats.

## `graph.py`
Contains functions to graph hats, kites, and their values.

## `hat.py`
Provides transformation functions for the hat to determine new coordinates when it undergoes different transformations.

## `kite.py`
Generates the coordinates of the kite's points based on the given coordinates in the polykite grid.

## `metrics.py`
Functions to determine the quality of the cipher.

## `metrics_batch.py`
Utilizes `metrics.py` functions to test across multiple data inputs.

## `benchmark.py`
Measures the algorithm's speed across different input sizes using benchmarking.
