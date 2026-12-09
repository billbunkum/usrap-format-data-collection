# _debug-comparePandas-and-Excel.py

Used in TEST 15 with adding extra Lat Long cols to avoid Validation strict "bug."
Validator was also throwing ERRORS because some Fields elsewhere were allowed to be FLOAT due to pd.select default np.nan resetting them to that codec;
fix was to re-assert "Int64"

Script used to compare two CSVs to see BYTE differences:
CSV before opening in Excel.
CSV after opening and saving in Excel.

Excel would silently re-assert "Int64" - wanted "format-script" to do the same.