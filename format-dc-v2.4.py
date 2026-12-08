# 'format-script'
#
# CAN DO THE FOLLOWING:
# 1. convert .csv in 'spatial' format into 'vida' format, i.e. ViDA codes
## - e.g. speed limit 30mph into ViDA code
#
# 2. Options help troubleshoot a .csv hot off Data Collection
## - identifying and/or stripping out Missing Rows
## - extrapolates/guesses Missing values, e.g. Speed limit, based on prev/proc RT_UNIQUE
#
# 3. Calculate required fields from 'spatial' data, e.g. 'Intersection road volume' from AADT

#############################################################################
# NAVIGATING THIS FILE
#############################################################################
# Search for the following terms:
## ANCHOR - search these for notable points
## SECTION - section breaks to organize code blocks
## WORKING - WiP, Bugs, etc.
## CHECK - Needs check (eventually)
#############################################################################

#############################################################################
# NOTES v. 2.6
#############################################################################

'''
- V2.6 Option 2 Features
  - [X] Add 'Latitude' and 'Longitude' cols (empty) to end of CSV, on Option 2.
  - [] Add `pd.Series` to `pd.select` so FLOAT numbers are changed to INT numbers (mimicking opening and saving CSV in Excel to correct ViDA Validator bug)
  - [] REMOVE --> Continue 'if file_format == 'vida' blocks
- V2.5
  - [X] For Option 1 "check spatial for missing", add 'Latitude' and 'Longitude' columns
    Idea is to use this .CSV for the actual work and adding missing fields, then easily copy back into the "Option-6...WORKFILE" workflow
- V2.4
  - [X] Default value of 6 for: "...star target" Fields
  - [X] Default value of 1 for 'Annual Fatality...' Field
  - [X] Reconfigure --> 'Intersection...' Fields to favor 'Intersection Type'
      - If 'Intersection Type' is None (12) then convert: 
        'Intersecting Road Volume' Not applicable (7)
        'Vehicle flow (AADT)' 0 (0) ???
        'Intersection Quality' Not applicable (3)
        'Intersection Channelisation' to Not present (1) as well
  - [X] Add Option 6 'Guess Missing' Feature --> extrapolate any Missing fields from prev/proc RT_UNIQUE
    - [X] 'Speed limit' Field (which will propogate to other 'speed...' fields with Option 2 'convert spatial')
    - [X] 'Lane Width...' Field
    - [X] 'Traffic_Last_Count' (AADT) or 'Intersection_road_volume' ???
    - [X] 'Number of Lanes' is slightly more complex as:
        'Lanes_Number_Cardinal'
        'Lanes_Total_Number_Driving'
  - [] CHECK // TEST --> Option 5 'strip missing' strips
      - [] 'Number of lanes'
      - [] 'Vehicle flow (AADT)'
      These should "never" happen with Option 6 'guess missing', but we should check to make sure they are stripped regardless
      - [] 'Lane width'
      - [] 'Speed limit'
  - [X] CHECK --> Bug in 'Speed limit' value, Validation Report says value '35' needed when it exists; maybe Typer Error? with Pandas?
    UPDATE --> "Bug" is in ViDA Validator specs being STRICT about "Optional" duplicate 'Latitude' and 'Longitude' columns at end of CSV; throws ERROR because counts incorrect number of Cols if those duplicates are not present, see v2.6 for FIX.
  - [] CHECK --> Is 'Median Type of Roadway' being derived??? Search 'derive' for def
  - [X] REMOVE --> 'if file_format == 'vida' blocks
    UPDATE --> See v2.6

- V2.3.4 BETA
  - [X] !!!Critical Bug - Option 5 is killing 'Image Reference' somehow!!!
  - [X] Fix Col name Errors shown by ViDA
  - [X] Deal with Col names ViDA claims need values - might be User error with ViDA site in choosing Dataset
  - [X] Correct Col 38 'Intersecting Road Volume' - add ViDA calc (we missed)
  - [X] Add Option 5 'Strip Missing Rows for ViDA'
    - [-] IDEA 1: read in 'missing-only' CSV as a 2nd batch();  a DEF uses the 'Image reference' to create a Mask; remove these Rows and OUTPUT a 'stripped' CSV
    - [X] IDEA 2: add onto `whitelist_cols()` with a `file_format` IF/ELSE clause; create a Mask with `.isna()` based on Whitelisted `keys`
  - [] SETUP needs REFACTOR into various DEF calls --> TBD
  - [X] Roads Cars Can Read set to ViDA Code '1' => Meets Specifications
  - [X] TEST - Make sure that Option 4 'create missing only' matches up with Option 1 'check spatial for missing log' and Option 2 'missing log'
    - RESULT 1 - Option 1 and 4 MATCH; they are both 'spatial' format
      Option 2 does NOT match and also only shows 'Number of Lanes' and 'AADT' because it is 'vida' format
      - [X] Check to see if Option 2 is catching everything it should
  - [] Option 5 'strip missing' does NOT strip 'Number of Lanes' (maybe others)
  - [X] Feature => check 'Median_type' to determine 'Median_Type_of_Roadway' if the latter is Missing.

- V2.3.3 Fixing MISSING LOG
  - [X] Should include RT_UNIQUE ( Road Name)
  - [X] Should include Image Reference

- V2.3.2 Addresses issues found during first real test with 056-spatial.csv
  - [X] Might need dummy info for:
    - [X] Coding Date --> today's date yyyy-mm-dd (as per ViDA req.)
    - [X] Section --> 'Uncollected State Roads'
  - [X] Ignore certain Fields for Option 1 'Check for Missing' when file_format is 'check_spatial'
    - [X] Area Type => derived from Urban_Area_Census
  - [X] Urban_Area_Census issues
    - [-] FIX 1: May need a TEST block which checks for appropriate Data, not just Blank Fields
        Sometimes, HIS uses entry other than 'Rural' and 'Urban', e.g. `Louisville/Jefferson County etc.`
        This causes issue with Option 2 'Convert Spatial' as it thinks the Field is Blank.
        --> TBD
      [X] FIX 2: Auto-decide a DEFAULT value (ASK ALEX ON THIS) # ANCHOR / WORKING: Need Instruction
        Currently, default is 'Urban' if Field is not 'Rural'
      [X] ASK ALEX ABOUT FIX 2
  - [-] _pushed_ SETUP needs REFACTOR into various DEF calls --> TBD

- V2.3.1 Adds Option '4' to create a CSV with only Rows with Missing Cells
  - Only check for necessary Cols
  - Works with other options EXCEPT for Option '1' Check Spatial for Missing Cells

- v2.3 Add workflow Feature, i.e. adds Option '3'.
  - Option '3' to 'CLEAN Spatial'
    - Removes unneeded Cols from Spatial file.
      - Workflow requires User to work from a Spatial file to make corrections, e.g. missing cells, incorrect data, etc., *not* a ViDA file.

- V2.2.3 Start changes to workflow & features, i.e. Options '1' and '2'.
  - DID NOT DO THIS - Removes references to 'sr4d'
    - NOTE_: present Functions have if/else concerning `file_format` == 'sr4d'; this is DEPRECATED.
    - Begins internal work for 2.2.4, testing 
  - Option '1' to CHECK Spatial for Missing
    - USAGE_: Outputs a single Missing Log .csv
      - OUTPUT-ConvertSpatial--someFilename-MissingCellsLog.csv
    - User then needs to correct Missing Cells within a Spatial file
  - Option '2' to 'CONVERT Spatial to ViDA'
    - USAGE_: Outputs two .csv; 1 Missing Log, 1 CSV prepared for ViDA upload
    - will take a Spatial .csv as INPUT and OUTPUT a someFile.csv
    - if Missing Cells (in necessary Rows), will OUTPUT a 'Missing Cell Log' file + Warning Message (ViDA RPS will fail. Missing Rows. See Log file.)

- V2.2.2 Fixes 'Number of Lanes' logic
- V2.2.1 Fixes 'Speed limit' logic
- V2.2 will provide a “log file” with Rows that ONLY have REQUIRED missing data.
- V2.1.3 creates .csv of rows with MISSING data, only Cols that 'matter', e.g. not Comments.
- V2.1.2 minor differences to startup and error messages
- V2.1.1 Begins logging missing cells but does not discriminate yet.
- V2.1 should take this one file and parse out all needed info., format, and export into proper SR4D format.
- Still need to know what file to run against and which Cols/format to export:
    Think it will be the "spatial" file with combined Batch and ArcGIS Cols

'''

#############################################################################
# USAGE // ANCHOR / WORKING 
#############################################################################
'''
1. Use Option 3 to 'clean' the Spatial file. You will use this file when Correcting.
2. Use Option 1 'Check Spatial' to check the 'cleaned' Spatial file for Missing Cells.
3. Use Option 4 to create a CSV of only Missing Rows (currently only works for 'spatial' format).
4. Use Option 2 'Convert Spatial' when all Missing Cells are complete.
5. Use Option 5 'Strip Missing' on 'vida' format for Testing / if Row data cannot be found
'''

#############################################################################
# NOTES
#############################################################################
'''
These are the 'spatial' fields from which several 'vida' fields are derived.
  1. Urban_Area_Census 
    - Area Type (ViDA)
  2. Speed_Limit_Posted_MPH 
    - Speed limit (ViDA)
  3. Median_Type_of_Roadway
  4. Lanes_Number_Cardinal
  5. Lanes_Total_Number_Driving
  6. Traffic_Last_Count 
    - Vehicle FLow (AADT) (ViDA)

'''

#############################################################################
# IMPORTS
#############################################################################
from builtins import print
from datetime import date

import argparse # allows terminal commands, e.g. --test, --help
import csv
import numpy as np # type: ignore # this allows NaN args, e.g. np.nan
import sys # for passing terminal arguments

# PANDAS Docs: https://pandas.pydata.org/pandas-docs/stable/user_guide/io.html
import pandas as pd # type: ignore

###################################################################################################################
# SETUP // ANCHOR / SECTION
###################################################################################################################

file_format = None
user_input = None

# Read in User's input file.csv as Panda dataframe -> batch
def get_batch():
  global file_format
  global user_input
  global filetype_user_input # Used in 'Option 4' for gaining Whitelist in whitelist_cols()
  print("Type 'q' to quit to exit")

  while True:
    user_choice = input('Salud!\n Choose one of the following "post-processing" options:\n (1) Check Spatial for Missing Cells,\n (2) Convert Spatial to ViDA + Missing Log,\n (3) Clean Spatial of Unneeded Cols,\n (4) Create Missing Only CSV,\n (5) Strip Missing from ViDA,\n (6) Guess Missing.\n\n Workflow is usually: 3, 6, 1, 4*, then 2.\n Can use 5 to Test \'good\' values:\n')
    
    if user_choice == '1':
      file_format = 'check_spatial'
     
    elif user_choice == '2': # Converts a Spatial file into a ViDA file
      file_format = 'convert_spatial' 

    elif user_choice == '3': # Removes unnecessary Cols in Spatial
      file_format = 'clean_spatial'

    elif user_choice == '4': # Creates CSV w/ only Missing or Problem Rows in 'user_input' format 
      file_format = 'create_missing_csv'
      filetype_user_input = input('What format is the input file?\n (1) Spatial\n ')

    elif user_choice == '5':
      file_format = 'strip_missing'

    elif user_choice == '6':
      file_format = 'guess_missing'

    elif user_choice.lower() == 'q':
      print('Exiting program...')
      sys.exit()

    else:
      print('That is not an option. I quit!')
      sys.exit()

    user_input = input('Enter .csv filename: ').strip()
  
    # Ensure .csv extension
    if not user_input.lower().endswith('.csv'):
      print('Remember the .csv extension')
      continue
    
    try:
      df = pd.read_csv(f'{user_input}', header='infer', skip_blank_lines=False, low_memory=False, encoding='latin1')
      print('File loaded and running\n')  
      if file_format == 'check_spatial':
        print('Outputs: 1 Missing Log file.')
      elif file_format == 'convert_spatial':
        print('Outputs: 1 Missing Log file and 1 CSV prepped for ViDA upload.')
      return df
    except FileNotFoundError:
      print(f'File {user_input} not found. Try again.')

# GETS the input CSV
batch = get_batch()

#  batch = pd.read_csv('use-this-test-spatial.csv', header='infer', skip_blank_lines=False, low_memory=False)
##   batch = pd.read_csv('use-this-test-batch.csv', header='infer', skip_blank_lines=False, low_memory=False)

# Create copy of BATCH to avoid destructive changes
input_batch = batch.copy() # For Option 1 Check Spatial
vida_batch = batch.copy() # For Option 2 Convert Spatial

###################################################################################################################
# FUNCTIONS CONVERT HIS FORMAT INTO ViDA NUMBERICAL CODES
###################################################################################################################

  # Letters are the corresponding Columns in the Excel sheets
  # Name is the HIS version of the ViDA name, e.g. Urban_Area_Census (HIS), Area_type (???)

###################################################################################################################
# DUMMY DATA Defs // ANCHOR / SECTION
###################################################################################################################
def coder_name():
  if file_format == 'vida':
    coder = 'Coder name'

  else:
    coder = 'Coder_name'

  vida_batch[f'{coder}'] = 'ktc_student@uky.edu'

def road_survey_date():
  if file_format == 'vida':
    survey = 'Road survey date'

  else:
    survey = 'Road_survey_date'

  vida_batch[f'{survey}'] = '20260420'

def landmark():
  if file_format == 'convert_spatial':
    landmark = 'Landmark'
    vida_batch[f'{landmark}'] = 'some landmark'
   
  else:
    landmark = 'Landmark'
    vida_batch[f'{landmark}'] = 'some landmark'

################################################################################################################### 
# DEFAULT DATA Defs // ANCHOR / SECTION
###################################################################################################################
def coding_date(): # ANCHOR // WORKING // test that ISO format works
  today = date.today()
  if file_format == 'vida':
    coding_date = 'Coding date'
  else:
    coding_date = 'Coding_date'

  vida_batch[f'{coding_date}'] = f'{today.isoformat()}T00:00:00'

def section(): 
  # Both 'spatial' and 'vida' use 'Section'
  vida_batch['Section'] = 'Uncollected State Roads'

def motorcycle_percentile():
  # bl: code '0'
  if file_format == 'vida':
    moto = 'Motorcycle %'

  else:
    moto = 'Motorcycle__'

  vida_batch[f'{moto}'] = 2 # code 2 => 0%; code 1 => not recorded

def roads_that_cars_can_read():
  # Data does not seem to be in HIS / flattened.gbd
  ## code 1 => 'meets specification', code 2 => 'does not meet specification'
  if file_format == 'vida':
    cars_read = 'Roads that cars can read'
    
  else:
    cars_read = 'Roads_that_cars_can_read'

  vida_batch[f'{cars_read}'] = 1

def star_rating_and_annual_fatality(): 
  columns = {
    'Vehicle_Occupant_Star_Rating_Policy_Target': 6,
    'Motorcycle_Star_Rating_Policy_Target': 6,
    'Pedestrian_Star_Rating_Policy_Target': 6,
    'Bicycle_Star_Rating_Policy_Target': 6,
    'Annual_Fatality_Growth_Multiplier': 1,
  } 
  # Assign values
#  vida_batch[list(columns.keys())] = list(columns.values())
#  vida_batch.loc[:, list(columns.keys())] = columns
  for col, val in columns.items():
    vida_batch[col] = val

###################################################################################################################
# CONVERT FORMAT Defs  // ANCHOR / SECTION
## These are run on Option 2 "Convert Spatial to ViDA"
###################################################################################################################
def area_type(): 
  # V: Urban_Area_Census -> gives info. as 'Rural' or 'Urban'
  area = 'Urban_Area_Census'
  
  vida_batch[f'{area}'] = vida_batch[f'{area}'].apply(classify_area) # Pandas provides the 'text' arg with .apply()

# AUX def for area_type()
def classify_area(text): # Pandas provides the 'text' arg with .apply()
  text = str(text).lower()
  if 'rural' in text:
    return 1
  elif 'urban' in text or 'county' in text or 'ky-in' in text:
    return 2
  else:
    return 1 # If NaN / missing / other, default to 'rural' ViDA code

def speed_limit(): # ANCHOR // CHECK // Do we need to use both 'series1' and 'series2' - are both cols required???
  # W: Speed_Limit_Posted_MPH
  speed = 'Speed_Limit_Posted_MPH'
#  limit = 'Speed_limit'

  # Move 'speed' col in batch into 'limit' col in vida_batch
#  vida_batch[f'{limit}'] = batch[f'{speed}']
  # Create 'limit' mask
#  series2 = vida_batch[f'{limit}']

#  speed_to_code(limit, series2)

  # Move 'speed' col in batch into 'speed' col in vida_batch // ANCHOR // CHECK // IS THIS NEEDED???
  vida_batch[f'{speed}'] = batch[f'{speed}'] 
  # Create 'speed' mask
  series1 = vida_batch[f'{speed}']

  speed_to_code(speed, series1)
 
def motorcycle_speed_limit():
# X: as Speed limit
  moto = 'Motorcycle_speed_limit'
  speed = 'Speed_Limit_Posted_MPH'

  # Process different from 'speed_limit()' because multiple columns here in play instead of one
  num = batch[f'{speed}'] # batch "speed" into 'num'; do this so we can pipe into 'speed_to_code()'
  vida_batch[f'{moto}'] = num # vida_batch "moto" is 'num' aka batch "speed"
  speed_to_code(moto, num)

def truck_speed_limit():
# Y: as Speed limit (unless listed)
  truck = 'Truck_speed_limit'
  speed = 'Speed_Limit_Posted_MPH'

  num = batch[f'{speed}']
  vida_batch[f'{truck}'] = num
  speed_to_code(truck, num)

def operating_speed_85th():
  # BQ: as Speed limit
  operating = 'Operating_Speed__85th_percentile_'
  speed = 'Speed_Limit_Posted_MPH'

  num = batch[f'{speed}']
  vida_batch[f'{operating}'] = num 
  speed_to_code(operating, num)

def operating_speed_mean():
  # BR: as Speed limit

  mean = 'Operating_Speed__mean_'
  speed = 'Speed_Limit_Posted_MPH'

  num = batch[f'{speed}']
  vida_batch[f'{mean}'] = num 
  speed_to_code(mean, num)

# CONVERT MPH speed etc into ViDA code
def speed_to_code(col, num):
  ## 'num' is a pandas.Series; 'col' is a string 'Column name'
  # np.select() will assign NaN as 0's, unless Default to 'np.nan'
  arr = np.select(
    [
      num >= 85, # code 45
      num >= 75, # code 43
      num >= 65, # code 41
      num >= 55, # code 39
      num >= 45, # code 37
      num >= 35, # code 35
      num >= 20, # code 33, I am including speeds of 20-34 here
      num < 20 # code 31
    ],
    [45, 43, 41, 39, 37, 35, 33, 31],
    default = np.nan 
  )

  vida_batch[col] = pd.Series(arr, index=num.index, name=col, copy=False).astype("Int64")

'''
  vida_batch[col] = np.select(
    [
      num >= 85, # code 45
      num >= 75, # code 43
      num >= 65, # code 41
      num >= 55, # code 39
      num >= 45, # code 37
      num >= 35, # code 35
      num >= 20, # code 33, I am including speeds of 20-34 here
      num < 20 # code 31
    ],
    [45, 43, 41, 39, 37, 35, 33, 31],
    default = np.nan 
  )
'''

def differential_speed_limits():
  # Z: as Speed limit (unless listed)
  # code is either '1' (not present) or '2' (present)
  diff = 'Differential_speed_limits'

  # EXPLAIN: Replace empty Strings with NaN (Pandas doesn't treat '' as Missing)
  vida_batch[f'{diff}'] = vida_batch[f'{diff}'].replace('', np.nan) ## This ensures it will be either a 0 or 1, thus should never be caught in Option 2 Missing Log
  # EXPLAIN: .notna() -> True if value exists; .astype(int) -> True = 1, False = 0
    # +1 -> 0-1 not present; 1-2 present
  vida_batch[f'{diff}'] = vida_batch[f'{diff}'].notna().astype(int) + 1

def number_of_lanes(): 
  # AO: 
  #  if Median_Type_of_Roadway = "Divided Highway" -> Lanes_Number_Cardinal
  #  if Median_Type_of_Roadway = "Undivided Highway" -> Lanes_Total_Number_Driving
  col = 'Number_of_lanes'
  cardinal = 'Lanes_Number_Cardinal'
  total_num = 'Lanes_Total_Number_Driving'
  median_type_of_roadway = 'Median_Type_of_Roadway'

  # Derive 'median' value from 'Median_type' (in case 'median' is NaN), so "filters" would skip those Cells
  median_type_of_roadway_col = derive_median_type_of_roadway()

  # Use 'median_type_of_roadway_col' to fill NaN cells
  batch[f'{median_type_of_roadway}'] = batch[f'{median_type_of_roadway}'].fillna(median_type_of_roadway_col)

  # Build filters for Divided and Undivided rows
  mask_div = batch[f'{median_type_of_roadway}'].isin(['Divided Highway', 'Divided'])
  mask_undiv = batch[f'{median_type_of_roadway}'].isin(['Undivided Highway', 'Undivided'])
#  mask_coup = batch[f'{median}'] == 'Couplet' # ANCHOR // WORKING // May or May not need this... ???

# Using mask1 & mask2 as a kind of if/else for Pandas
## to apply correct fields from 'lanes num cardinal' and 'lanes_total_num' in 'batch' to 'Number of lanes' in 'vida_batch'
#  vida_batch.loc[mask_div, f'{col}'] = batch.loc[mask_div, f'{cardinal}']
#  vida_batch.loc[mask_undiv, f'{col}'] = batch.loc[mask_undiv, f'{total_num}']

  vida_batch.loc[mask_div, f'{col}'] = batch.loc[mask_div, f'{col}']
  vida_batch.loc[mask_undiv, f'{col}'] = batch.loc[mask_undiv, f'{col}']

  # Need to call two separate functions because value of '3' and '> 4' works differently for each
  number_of_lanes_to_code_undivided(col, mask_undiv)
  number_of_lanes_to_code_divided(col, mask_div)

# AUX Function
def number_of_lanes_to_code_undivided(col, mask_undiv):
  # Assign ViDA CODES to fields with 'Undivided' Median Type in 'vida_batch' for 'Number of lanes'
    ## Assuming Undivided, if Lanes_Total_Number_Driving = 5, must be 3 & 2, so code 6
    ## ~, if Lanes_Total_Number_Driving = 3, must be 2 & 1, so code 5

  # Values for cells in 'col'
  series = vida_batch.loc[mask_undiv, col]
  
  arr = np.select(
    [
      series >= 6,
      series == 5,
      series == 4,
      series == 3,
      series == 2,
      series == 1
    ],
    [4, 6, 4, 5, 2, 1],
    default = series, 
  )

  vida_batch[col] = vida_batch[col].astype("Int64")
  vida_batch.loc[mask_undiv, col] = pd.Series(arr, index=series.index, name=col, copy=False).astype("Int64")
 
# AUX Function 
def number_of_lanes_to_code_divided(col, mask_div): 
  # Assign ViDA CODES to fields with 'Divided' Median Type in 'vida_batch' for 'Number of lanes'

  # Values for cells in 'col'
  series = vida_batch.loc[mask_div, col]
  
  arr = np.select(
    [
      series >= 4,
      series == 3,
      series == 2,
      series == 1
    ],
    [4, 3, 2, 1],
    default = series,
  )

  vida_batch[col] = vida_batch[col].astype("Int64")
  vida_batch.loc[mask_div, col] = pd.Series(arr, index=series.index, name=col, copy=False).astype("Int64") 
  
def lane_width():
  # ap: lane_width_feet 
#  lane = 'lane_width' # for vida
  col = 'Lane_Width_Feet' # for export from arcgis
  lane_width = 'Lane_width'
 
  vida_batch[f'{lane_width}'] = batch[f'{col}']
  widths = vida_batch[f'{lane_width}']

  lane_width_to_code(lane_width, widths)

# AUX Function
# convert lane_width_feet into vida code and place into 'lane_width'
def lane_width_to_code(col, widths):
  arr = np.select(
    [
      widths >= 10.66,
      widths >= 9.02,
      widths >= 0
    ],
    [1, 2, 3],
    default = np.nan
  )

  vida_batch[col] = pd.Series(arr, index=widths.index, name=col, copy=False).astype("Int64")

'''
3	narrow (≥ 0m to < 2.75m) -> >= 0ft to < 9.02ft
2	medium (≥ 2.75m to < 3.25m) -> >= 9.02ft to < 10.66ft
1	wide (≥ 3.25m) -> >= 10.66ft

'''

def vehicle_flow(): # a.k.a. aadt and Traffic_Last_Count
  # bk: traffic_last_count
  # the code for this is the number
  flow = 'Traffic_Last_Count'

  # Change 'Traffic_Last_Count' BLANKS to 0 (which will result in ViDA code 7 for after aadt/2 => 'Intersecting_Road_Volume')
  mask_aadt_blanks = batch['Traffic_Last_Count'].isna()
  batch.loc[mask_aadt_blanks, 'Traffic_Last_Count'] = 0

  merge_lane_check()

  mask = batch[f'{flow}'].notna()
  vida_batch.loc[mask, f'{flow}'] = batch.loc[mask, f'{flow}'] 

def merge_lane_check():
  mask_intersection_type = (batch['Intersection_type'] == 1) & (batch['Traffic_Last_Count'].isna() | (batch['Traffic_Last_Count'] == 0)
                                                                ) # merge lane, if 'Traffic_Last_Count' is BLANK or 0
  batch.loc[mask_intersection_type, 'Traffic_Last_Count'] = 1 # not 0, lest 'Intersecting Road Volume' is ViDA 7 'n/a', for Merge Lane, we need at least '1' so ViDA code 6 '1 to 100' for those Intersections.
  
# Calculate Intersecting road volume from AADT / 2; Covert to ViDA code
def intersecting_road_volume(): 
  # al: traffic_last_count / 2 (calculation)
    # in other words: vehicle_flow / 2
  vol = 'Intersecting_road_volume'
#    flow = 'Vehicle_flow__AADT_'
  flow = 'Traffic_Last_Count'

  ## explain: 'mask' becomes the series, can use .loc for if, or np.where(cond, true, false) for if/else
    # python if/else  won't work cos these are series' not singular values
  # Avoid divisions by Zero and NaN
  mask = batch[f'{flow}'].notna()

  # Calculate vehicle flow (aadt) / 2 for each cell in intersecting road volume
    ## Put into 'vida_batch'
    ### round and cast back to a nullable int type that Pandas supports
  half = batch.loc[mask, f'{flow}'] / 2
  vida_batch.loc[mask, f'{vol}'] = pd.Series(
    np.copysign(np.floor(np.abs(half) + 0.5), half),
      index=half.index,
      ).astype('Int64')  
  
  num = vida_batch[f'{vol}']

  road_volume_to_code(vol, num)

# AUX def for converting Intersecting Road Volume to ViDA code
def road_volume_to_code(vol, num):
  vida_batch[vol] = np.select(
    [
      num >= 15000, 
      num >= 10000,
      num >= 5000,
      num >= 1000,
      num >= 100,
      num >= 1,
      num < 1,
    ],
    [1, 2, 3, 4, 5, 6, 7]
  )

'''
1	≥15,000 vehicles
2	10,000 to 15,000 vehicles
3	5,000 to 10,000 vehicles
4	1,000 to 5,000 vehicles
5	100 to 1,000 vehicles
6	1 to 100 vehciles
7	Not applicable

'''

# EXPORT Function
# GATHERS needed elements from 'vida_batch' into a Spatial or ViDA formats as dictated by 'file_format' when script is run
  ## ALSO CALLS 'log()' for Missing Cells
def conversion_csv():
  col_conversion = {}

  # Convert Column Names
  if file_format == 'convert_spatial': # Converts Spatial cols into ViDA cols
    col_conversion = {  # ViDA col <- Spatial col
      'Coder name': vida_batch['Coder_name'],
      'Coding date': vida_batch['Coding_date'],
      'Road survey date': vida_batch['Road_survey_date'],
      'Image reference': vida_batch['Image_reference'],
      'Road name': vida_batch['Road_name'],
      'Section': vida_batch['Section'],
      'Distance': vida_batch['Distance'],
      'Length': vida_batch['Length'],
      'Latitude': vida_batch['Latitude'],
      'Longitude': vida_batch['Longitude'],
      'Landmark': vida_batch['Landmark'],
      'Comments': vida_batch['Comments'],
      'Carriageway': vida_batch['Carriageway'],
      'Upgrade cost': vida_batch['Upgrade_cost'],
      'Motorcycle observed flow': vida_batch['Motorcycle_observed_flow'],
      'Bicycle observed flow': vida_batch['Bicycle_observed_flow'],
      'Pedestrian observed flow across the road': vida_batch['Pedestrian_observed_flow_across_the_road'],
      'Pedestrian observed flow along the road driver-side': vida_batch['Pedestrian_observed_flow_along_the_road_driver_side'],
      'Pedestrian observed flow along the road passenger-side': vida_batch['Pedestrian_observed_flow_along_the_road_passenger_side'],
      'Land use - driver-side': vida_batch['Land_use___driver_side'],
      'Land use - passenger-side': vida_batch['Land_use___passenger_side'],
      'Area type': vida_batch['Urban_Area_Census'],
      'Speed limit': vida_batch['Speed_Limit_Posted_MPH'], # HERE
#      'Speed limit': vida_batch['Speed_limit'],
      'Motorcycle speed limit': vida_batch['Motorcycle_speed_limit'],
      'Truck speed limit': vida_batch['Truck_speed_limit'],
      'Differential speed limits': vida_batch['Differential_speed_limits'],
      'Median type': vida_batch['Median_type'],
      'Centreline rumble strips': vida_batch['Centreline_rumble_strips'],
      'Roadside severity - driver-side distance': vida_batch['Roadside_severity___driver_side_distance'],
      'Roadside severity - driver-side object': vida_batch['Roadside_severity___driver_side_object'],
      'Roadside severity - passenger-side distance': vida_batch['Roadside_severity___passenger_side_distance'],
      'Roadside severity - passenger-side object': vida_batch['Roadside_severity___passenger_side_object'],
      'Shoulder rumble strips': vida_batch['Shoulder_rumble_strips'],
      'Paved shoulder - driver-side': vida_batch['Paved_shoulder___driver_side'],
      'Paved shoulder - passenger-side': vida_batch['Paved_shoulder___passenger_side'],
      'Intersection type': vida_batch['Intersection_type'],
      'Intersection channelisation': vida_batch['Intersection_channelisation'],
      'Intersecting road volume': vida_batch['Intersecting_road_volume'],
      'Intersection quality': vida_batch['Intersection_quality'],
      'Property access points': vida_batch['Property_access_points'],
      'Number of lanes': vida_batch['Number_of_lanes'],
      'Lane width': vida_batch['Lane_width'],
      'Curvature': vida_batch['Curvature'],
      'Quality of curve': vida_batch['Quality_of_curve'],
      'Grade': vida_batch['Grade'],
      'Road condition': vida_batch['Road_condition'],
      'Skid resistance / grip': vida_batch['Skid_resistance___grip'],
      'Delineation': vida_batch['Delineation'],
      'Street lighting': vida_batch['Street_lighting'],
      'Pedestrian crossing facilities - inspected road': vida_batch['Pedestrian_crossing_facilities___inspected_road'],
      'Pedestrian crossing quality': vida_batch['Pedestrian_crossing_quality'],
      'Pedestrian crossing facilities - intersecting road': vida_batch['Pedestrian_crossing_facilities___intersecting_road'],
      'Pedestrian fencing': vida_batch['Pedestrian_fencing'],
      'Speed management / traffic calming': vida_batch['Speed_management___traffic_calming'],
      'Vehicle parking': vida_batch['Vehicle_parking'],
      'Sidewalk - driver-side': vida_batch['Sidewalk___driver_side'],
      'Sidewalk - passenger-side': vida_batch['Sidewalk___passenger_side'],
      'Service road': vida_batch['Service_road'],
      'Facilities for motorised two wheelers': vida_batch['Facilities_for_motorised_two_wheelers'],
      'Facilities for bicycles': vida_batch['Facilities_for_bicycles'],
      'Roadworks': vida_batch['Roadworks'],
      'Sight distance': vida_batch['Sight_distance'],
      'Vehicle flow (AADT)': vida_batch['Traffic_Last_Count'],
      'Motorcycle %': vida_batch['Motorcycle__'],
      'Pedestrian peak hour flow across the road': vida_batch['Pedestrian_peak_hour_flow_across_the_road'],
      'Pedestrian peak hour flow along the road driver-side': vida_batch['Pedestrian_peak_hour_flow_along_the_road_driver_side'],
      'Pedestrian peak hour flow along the road passenger-side': vida_batch['Pedestrian_peak_hour_flow_along_the_road_passenger_side'],
      'Bicycle peak hour flow': vida_batch['Bicycle_peak_hour_flow'],
      'Operating Speed (85th percentile)': vida_batch['Operating_Speed__85th_percentile_'],
      'Operating Speed (mean)': vida_batch['Operating_Speed__mean_'],
      'Roads that cars can read': vida_batch['Roads_that_cars_can_read'],
      'Vehicle Occupant Star Rating Policy Target': vida_batch['Vehicle_Occupant_Star_Rating_Policy_Target'],
      'Motorcycle Star Rating Policy Target': vida_batch['Motorcycle_Star_Rating_Policy_Target'],
      'Pedestrian Star Rating Policy Target': vida_batch['Pedestrian_Star_Rating_Policy_Target'],
      'Bicycle Star Rating Policy Target': vida_batch['Bicycle_Star_Rating_Policy_Target'],
      'Annual Fatality Growth Multiplier': vida_batch['Annual_Fatality_Growth_Multiplier'],
      'School zone warning': vida_batch['School_zone_warning'],
      'School zone crossing supervisor': vida_batch['School_zone_crossing_supervisor']
    }
  elif file_format == 'convert_vida': # ANCHOR // WORKING // THIS CURRENTLY NOT IN PLAY // Converts ViDA cols into Spatial cols
    col_conversion = { # Spatial Col <- ViDA Col
    'Coder_name': vida_batch['Coder name'],
    'Coding_date': vida_batch['Coding date'],
    'Road_survey_date': vida_batch['Road survey date'],
    'Image_reference': vida_batch['Image reference'],
    'Road_name': vida_batch['Road name'],
    'Section': vida_batch['Section'],
    'Distance': vida_batch['Distance'],
    'Length': vida_batch['Length'],
    'Latitude': vida_batch['Latitude'],
    'Longitude': vida_batch['Longitude'],
    'Landmark': vida_batch['Landmark'],
    'Comments': vida_batch['Comments'],
    'Carriageway': vida_batch['Carriageway'],
    'Upgrade_cost': vida_batch['Upgrade cost'],
    'Motorcycle_observed_flow': vida_batch['Motorcycle observed flow'],
    'Bicycle_observed_flow': vida_batch['Bicycle observed flow'],
    'Pedestrian_observed_flow_across_the_road': vida_batch['Pedestrian observed flow across the road'],
    'Pedestrian_observed_flow_along_the_road_driver_side': vida_batch['Pedestrian observed flow along the road driver-side'],
    'Pedestrian_observed_flow_along_the_road_passenger_side': vida_batch['Pedestrian observed flow along the road passenger-side'],
    'Land_use___driver_side': vida_batch['Land use - driver-side'],
    'Land_use___passenger_side': vida_batch['Land use - passenger-side'],
    'Urban_Area_Census': vida_batch['Area type'],
    'Speed_limit': vida_batch['Speed limit'],
    'Motorcycle_speed_limit': vida_batch['Motorcycle speed limit'],
    'Truck_speed_limit': vida_batch['Truck speed limit'],
    'Differential_speed_limits': vida_batch['Differential speed limits'],
    'Median_type': vida_batch['Median type'],
    'Centreline_rumble_strips': vida_batch['Centreline rumble strips'],
    'Roadside_severity___driver_side_distance': vida_batch['Roadside severity - driver-side distance'],
    'Roadside_severity___driver_side_object': vida_batch['Roadside severity - driver-side object'],
    'Roadside_severity___passenger_side_distance': vida_batch['Roadside severity - passenger-side distance'],
    'Roadside_severity___passenger_side_object': vida_batch['Roadside severity - passenger-side object'],
    'Shoulder_rumble_strips': vida_batch['Shoulder rumble strips'],
    'Paved_shoulder___driver_side': vida_batch['Paved shoulder - driver-side'],
    'Paved_shoulder___passenger_side': vida_batch['Paved shoulder - passenger-side'],
    'Intersection_type': vida_batch['Intersection type'],
    'Intersection_channelisation': vida_batch['Intersection channelisation'],
    'Intersecting_road_volume': vida_batch['Intersecting road volume'],
    'Intersection_quality': vida_batch['Intersection quality'],
    'Property_access_points': vida_batch['Property access points'],
    'Number_of_lanes': vida_batch['Number of lanes'],
    'Lane_width': vida_batch['Lane width'],
    'Curvature': vida_batch['Curvature'],
    'Quality_of_curve': vida_batch['Quality of curve'],
    'Grade': vida_batch['Grade'],
    'Road_condition': vida_batch['Road condition'],
    'Skid_resistance___grip': vida_batch['Skid resistance / grip'],
    'Delineation': vida_batch['Delineation'],
    'Street_lighting': vida_batch['Street lighting'],
    'Pedestrian_crossing_facilities___inspected_road': vida_batch['Pedestrian crossing facilities - inspected road'],
    'Pedestrian_crossing_quality': vida_batch['Pedestrian crossing quality'],
    'Pedestrian_crossing_facilities___intersecting_road': vida_batch['Pedestrian crossing facilities - intersecting road'],
    'Pedestrian_fencing': vida_batch['Pedestrian fencing'],
    'Speed_management___traffic_calming': vida_batch['Speed management / traffic calming'],
    'Vehicle_parking': vida_batch['Vehicle parking'],
    'Sidewalk___driver_side': vida_batch['Sidewalk - driver-side'],
    'Sidewalk___passenger_side': vida_batch['Sidewalk - passenger-side'],
    'Service_road': vida_batch['Service road'],
    'Facilities_for_motorised_two_wheelers': vida_batch['Facilities for motorised two wheelers'],
    'Facilities_for_bicycles': vida_batch['Facilities for bicycles'],
    'Roadworks': vida_batch['Roadworks'],
    'Sight_distance': vida_batch['Sight distance'],
    'Traffic_Last_Count': vida_batch['Vehicle flow (AADT)'],
    'Motorcycle__': vida_batch['Motorcycle %'],
    'Pedestrian_peak_hour_flow_across_the_road': vida_batch['Pedestrian peak hour flow across the road'],
    'Pedestrian_peak_hour_flow_along_the_road_driver_side': vida_batch['Pedestrian peak hour flow along the road driver-side'],
    'Pedestrian_peak_hour_flow_along_the_road_passenger_side': vida_batch['Pedestrian peak hour flow along the road passenger-side'],
    'Bicycle_peak_hour_flow': vida_batch['Bicycle peak hour flow'],
    'Operating_Speed__85th_percentile_': vida_batch['Operating Speed (85th percentile)'],
    'Operating_Speed__mean_': vida_batch['Operating Speed (mean)'],
    'Roads_that_cars_can_read': vida_batch['Roads that cars can read'],
    'Vehicle_Occupant_Star_Rating_Policy_Target': vida_batch['Vehicle Occupant Star Rating Policy Target'],
    'Motorcycle_Star_Rating_Policy_Target': vida_batch['Motorcycle Star Rating Policy Target'],
    'Pedestrian_Star_Rating_Policy_Target': vida_batch['Pedestrian Star Rating Policy Target'],
    'Bicycle_Star_Rating_Policy_Target': vida_batch['Bicycle Star Rating Policy Target'],
    'Annual_Fatality_Growth_Multiplier': vida_batch['Annual Fatality Growth Multiplier'],
    'School_zone_warning': vida_batch['School zone warning'],
    'School_zone_crossing_supervisor': vida_batch['School zone crossing supervisor'],
  }

  new_df = pd.DataFrame(col_conversion)

  # Gathers 'keys' aka Cols from either ViDA or Spatial, depending on 'file_format' aka 'user_choice'
  col_conversion_keys = col_conversion.keys()
  log_missing = logs(new_df, col_conversion_keys)

  return new_df, log_missing

# AUX DRY def; gathers necessary Cols
def whitelist_cols():
  #'Access_Control_Type',
  if file_format == 'clean_spatial': # This ignores extrenuous HIS Cols gotten from ArcGIS export; 'cleans' the file of those for better workflow efficiency
    whitelist = [
      'Annual_Fatality_Growth_Multiplier',
      'Area_type',
      'Bicycle_observed_flow',
      'Bicycle_peak_hour_flow',
      'Bicycle_Star_Rating_Policy_Target',
      'Carriageway',
      'Centreline_rumble_strips',
      'Coder_name',
      'Coding_date',
      'Comments',
      'Curvature',
      'Delineation',
      'Differential_speed_limits',
      'Distance',
      'Facilities_for_bicycles',
      'Facilities_for_motorised_two_wheelers',
      'Grade',
      'Image_reference',
      'Intersecting_road_volume',
      'Intersection_channelisation',
      'Intersection_quality',
      'Intersection_type',
      'Land_use___driver_side',
      'Land_use___passenger_side',
      'Landmark',
      'Lane_width',
      'Lane_Width_Feet',
      'Lanes_Number_Cardinal',
      'Lanes_Total_Number_Driving',
      'Latitude',
      'Length',
      'Longitude',
      'Median_type',
      'Median_Type_of_Roadway',
      #'Median_Width_Feet', # ANCHOR // CHECK // Do not think I need this at all for any calculations 
      'Motorcycle__',
      'Motorcycle_observed_flow',
      'Motorcycle_speed_limit',
      'Motorcycle_Star_Rating_Policy_Target',
      'Number_of_lanes',
      'Operating_Speed__85th_percentile_',
      'Operating_Speed__mean_',
      'Paved_shoulder___driver_side',
      'Paved_shoulder___passenger_side',
      'Pedestrian_crossing_facilities___inspected_road',
      'Pedestrian_crossing_facilities___intersecting_road',
      'Pedestrian_crossing_quality',
      'Pedestrian_fencing',
      'Pedestrian_observed_flow_across_the_road',
      'Pedestrian_observed_flow_along_the_road_driver_side',
      'Pedestrian_observed_flow_along_the_road_passenger_side',
      'Pedestrian_peak_hour_flow_across_the_road',
      'Pedestrian_peak_hour_flow_along_the_road_driver_side',
      'Pedestrian_peak_hour_flow_along_the_road_passenger_side',
      'Pedestrian_Star_Rating_Policy_Target',
      'Property_access_points',
      'Quality_of_curve',
      'Road_condition',
      'Road_name',
      'Road_survey_date',
      'Roadside_severity___driver_side_distance',
      'Roadside_severity___driver_side_object',
      'Roadside_severity___passenger_side_distance',
      'Roadside_severity___passenger_side_object',
      'Roads_that_cars_can_read',
      'Roadworks',
      'School_zone_crossing_supervisor',
      'School_zone_warning',
      'Section',
      'Service_road',
      'Shoulder_rumble_strips',
      'Sidewalk___driver_side',
      'Sidewalk___passenger_side',
      'Sight_distance',
      'Skid_resistance___grip',
#      'Speed_limit',
      'Speed_Limit_Posted_MPH',
      'Speed_management___traffic_calming',
      'Street_lighting',
      'Traffic_Last_Count',
      'Truck_speed_limit',
      'Upgrade_cost',
      'Urban_Area_Census',
      'Vehicle_Occupant_Star_Rating_Policy_Target',
      'Vehicle_parking'
    ]
  # This only checks necessary Cols, in Spatial format, as others are either Dummy data or unnecessary for ViDA's purposes
  elif file_format == 'check_spatial' or (file_format == 'create_missing_csv' and filetype_user_input == '1'): 
    whitelist = [
      'Bicycle_observed_flow',
      'Bicycle_peak_hour_flow',
      'Carriageway',
      'Centreline_rumble_strips',
      'Curvature',
      'Delineation',
      'Distance',
      'Facilities_for_bicycles',
      'Facilities_for_motorised_two_wheelers',
      'Grade',
      'Image_reference',
      'Intersection_channelisation',
      'Intersection_quality',
      'Intersection_type',
      'Land_use___driver_side',
      'Land_use___passenger_side',
      'Lane_Width_Feet',
      'Lanes_Number_Cardinal',
      'Lanes_Total_Number_Driving',
      'Latitude',
      'Length',
      'Longitude',
      'Median_type',
      'Median_Type_of_Roadway',
      'Median_Width_Feet',
      'Motorcycle_observed_flow',
      'Paved_shoulder___driver_side',
      'Paved_shoulder___passenger_side',
      'Pedestrian_crossing_facilities___inspected_road',
      'Pedestrian_crossing_facilities___intersecting_road',
      'Pedestrian_crossing_quality',
      'Pedestrian_fencing',
      'Pedestrian_observed_flow_across_the_road',
      'Pedestrian_observed_flow_along_the_road_driver_side',
      'Pedestrian_observed_flow_along_the_road_passenger_side',
      'Pedestrian_peak_hour_flow_across_the_road',
      'Pedestrian_peak_hour_flow_along_the_road_driver_side',
      'Pedestrian_peak_hour_flow_along_the_road_passenger_side',
      'Property_access_points',
      'Quality_of_curve',
      'Road_condition',
      'Road_name',
      'Roadside_severity___driver_side_distance',
      'Roadside_severity___driver_side_object',
      'Roadside_severity___passenger_side_distance',
      'Roadside_severity___passenger_side_object',
      'Roadworks',
      'School_zone_crossing_supervisor',
      'School_zone_warning',
      'Service_road',
      'Shoulder_rumble_strips',
      'Sidewalk___driver_side',
      'Sidewalk___passenger_side',
      'Sight_distance',
      'Skid_resistance___grip',
      'Speed_Limit_Posted_MPH',
      'Speed_management___traffic_calming',
      'Street_lighting',
      'Traffic_Last_Count',
      'Upgrade_cost',
      'Urban_Area_Census',
      'Vehicle_parking',
    ]

  return whitelist 


# Creates df for Rows with Missing Data
def logs(new_df, col_keys):
  # Option 2 - Cols are already converted to 'vida' at this point, i.e. different results on Missing
  if file_format == 'convert_spatial':
    
    blacklist = [
      'Reference ID', 'Comments', 'Landmark', 'Annual Fatality Growth Multiplier', 'Roads that cars can read', 'Vehicle Occupant Star Rating Policy Target', 'Motorcycle Star Rating Policy Target', 'Pedestrian Star Rating Policy Target', 'Bicycle Star Rating Policy Target'
    ] 

    ## This is a safety measure in case 'key' doesn't quite appear; stops code from crashing
    ### Give me the KEY for Key in vida_keys only if Key is in new_df.columns and not in blacklist
    valid_keys = [key for key in col_keys if key in new_df.columns and key not in blacklist]

# Gets integer coordinates of NaNs
    rows, cols = np.where(new_df[valid_keys].isna())

    # Create a Col for ROWS and a Col for COLUMNS
    missing_cells = []
    for row_id, col_id in zip(rows, cols):
      row_label = new_df.index[row_id]
      row_data = new_df.iloc[row_id]
      
      missing_cells.append({
        'Row': row_label,
        'Road_name': row_data['Road name'],
        'Image_reference': row_data['Image reference'],
        'Column': valid_keys[col_id],
        'Latitude': row_data['Latitude'],
        'Longitude': row_data['Longitude']
      })

    log_missing = pd.DataFrame(missing_cells, columns=['Row', 'Road_name', 'Image_reference', 'Column', 'Latitude', 'Longitude'])

  elif file_format == 'check_spatial': 
    whitelist = whitelist_cols()
    ## This is a safety measure in case 'key' doesn't quite appear; stops code from crashing
    ### Give me the KEY for Key in vida_keys only if Key is in new_df.columns and in whitelist

    blacklist = ['Urban_Area_Census'] # This is handled during Option 2 'Convert Spatial'
   
    valid_keys = [key for key in col_keys if key in new_df.columns and key in whitelist and key not in blacklist]

    # Gets integer coordinates of NaNs
    rows, cols = np.where(new_df[valid_keys].isna())

    # Create a Col for ROWS and a Col for COLUMNS
    missing_cells = []
    for row_id, col_id in zip(rows, cols):
      row_label = new_df.index[row_id]
      row_data = new_df.iloc[row_id]
      col_name = valid_keys[col_id]
      median = row_data['Median_Type_of_Roadway']
      
      # Check for 'Median_Type_of_Roadway' as having 'Divided', 'Divided Highway', 'Undivided', 'Undivided Highway', or 'Couplet'
      ## To determine if 'Lanes_Number_Cardinal' (divided) or 'Lanes_Total_Number_Driving' (undivided) are included in Log
 
      # Continue onto next iterable with `continue` without adding to .append() if:
      if col_name == 'Lanes_Total_Number_Driving' and median in ['Divided', 'Divided Highway']:
        continue
      if col_name == 'Lanes_Number_Cardinal' and median in ['Undivided', 'Undivided Highway']:
        continue
      
      missing_cells.append({
        'Row': row_label,
        'Road_name': row_data['Road_name'],
        'Image_reference': row_data['Image_reference'],
        'Column': col_name,
        'Median': median,
        'Latitude': row_data['Latitude'],
        'Longitude': row_data['Longitude']
      })

    log_missing = pd.DataFrame(missing_cells, columns=['Row', 'Road_name', 'Image_reference', 'Column', 'Median', 'Latitude', 'Longitude'])
  #  mask = new_df[valid_keys].isna().any(axis=1)

  return log_missing 

# Returns a Spatial file without unnecessary Cols
## Called with Option '3'
def clean_spatial():
#  rt_unique = 'Road_name'
  whitelist = whitelist_cols()
  dirty_df = batch.copy()
  
  # Strip whitespace, convert to string, and handle nulls safely
#  dirty_df[rt_unique] = dirty_df[rt_unique].astype(str).str.strip()

  clean_df = dirty_df[whitelist]

  return clean_df

# Option '4' def which pulls Missing Rows from a CSV ('user_input') and creates a CSV in that same format
def create_missing_csv(): 
  whitelist = whitelist_cols()
  input_df = batch.copy() # copy the 'user_input' CSV
  input_df_keys = input_df.keys()

  valid_keys = [key for key in input_df_keys if key in whitelist]

  # Gathers ROWS (axis=1) where ANY cell is missing (isna)
  mask = input_df[valid_keys].isna().any(axis=1) 
  
  missing_only_df = input_df[mask] # filters original df ('input_df')

  return missing_only_df

def strip_missing(): # // ANCHOR // WORKING // Need add other Req. Cols to 'mask2' ???
  # CURRENTLY DEALS WITH 'vida' ONLY; 'spatial' will return an Empty df.
  ## needs a 'whitelist' to work???
  input_df = batch.copy()

  # blacklist unrequired Cols (doesn't matter if blank but are needed Rows), then any Col with a missing cell is stripped
  blacklist = [
     'Comments',
     'Annual Fatality Growth Multiplier',
     'Vehicle Occupant Star Rating Policy Target',
     'Motorcycle Star Rating Policy Target',
     'Pedestrian Star Rating Policy Target',
     'Bicycle Star Rating Policy Target',
  ]
  valid_keys = [key for key in input_df if key not in blacklist]

  mask = input_df[valid_keys].notna().any(axis=1) # drops rows with any missing values

  # SHOULD BE FIXED WITH SETTING NaN WITHIN FUNCTIONS RATHER THAN DEALING WITH 0 AS A VALUE
  # mask2 removes Cells set to 0 by default because they were NaN/Missing
#  mask2 = input_df['Speed limit'] != 0 # drops 'speed limit' if it is 0 ( np.switch defaults to 0 if NaN in 'speed_limit()' )

  # combine both masks
#  new_df = input_df[mask & mask2].copy()

  new_df = input_df[mask].copy()
#  new_df = input_df[mask]

  return new_df

###################################################################################################################
# NEW FEATURES // ANCHOR // SECTION
###################################################################################################################

# Derive 'MToR' from 'Median Type' so 'Number of lanes' can be converted on Option 2 'Convert Spatial'
## Makes sure there is an 'MToR' based on 'Median Type' and that the 'MToR' is standard 'Divided Highway' or 'Undivided Highway'
## Unless there is no 'Median Type' but HIS has given an 'MToR' of some sort - likely alerted from ViDA Validation Report and needs to be _manually_ coded at that point.
def derive_median_type_of_roadway(): 
  ## This must happen before Option 2 Convert Spatial, as 'vida' format doesn't have 'Median_Type_of_Roadway'
  ### 'Median_Type_of_Roadway' is used to derive 'Number of Lanes'; but the pattern seems to be,
  #### if no 'MToR' then both 'Lanes_Number_Cardinal' and 'Lanes_Total_Number_Driving' are Missing
  df = batch.copy()

  conditions = [
    df['Median_type'].isin([1, 2, 3, 4, 5, 6, 7, 9, 12, 15]),
    df['Median_type'].isin([8, 10, 11, 13, 14])  
  ]

  choices = ['Divided Highway', 'Undivided Highway']
  
  df['Median_Type_of_Roadway'] = np.select(
    conditions, 
    choices, 
    default=df['Median_Type_of_Roadway']
  )
  
  return df['Median_Type_of_Roadway']
'''
    Median type
      Divided Highway if Code:
        9	  Flexible posts
        7 	Physical median width 0 to <1m
        6	  Physical median width 1 to <5m
        5	  Physical median width 5 to <10m
        2	  Safety barrier - concrete
        1	  Safety barrier - metal
        12	Safety barrier - motorcycle friendly
        15	Safety barrier - wire rope
        4	  Physical median width 10 to <20m
        3	  Physical median width >=20m

      Undivided Highway if Code:
        13	One way
        11	Centre line
        14	Wide centre line (0.3m to 1m)
        10	Central hatching (>1m)
        8	  Continuous central turning lane
'''

# Called with Option 6 'guess missing'; guesses 'Speed limit', 'Lane width' based on prev/proc RT_UNIQUE
def guess_missing():
  new_df = batch.copy().reset_index(drop=True)
  rt_unique = 'Road_name'
  speed = 'Speed_Limit_Posted_MPH'
  lane_width = 'Lane_Width_Feet'
  traffic_last_count = 'Traffic_Last_Count'
  lanes_number_cardinal = 'Lanes_Number_Cardinal'
  lanes_total_number_driving = 'Lanes_Total_Number_Driving'
  number_of_lanes = 'Number_of_lanes'

  new_df = guess_field(new_df, rt_unique, speed)
  new_df = guess_field(new_df, rt_unique, lane_width)
  new_df = guess_field(new_df, rt_unique, traffic_last_count)

  new_df = guess_number_of_lanes(new_df, rt_unique, number_of_lanes, lanes_number_cardinal, lanes_total_number_driving)
  new_df = guess_median_type_of_roadway(new_df)

  return new_df
'''
  # Explicit Speed Limit Imputation
  ffilled_speed = new_df.groupby(rt_unique, sort=False)[speed].ffill()
  bfilled_speed = new_df.groupby(rt_unique, sort=False)[speed].bfill()
  new_df[speed] = ffilled_speed.fillna(bfilled_speed)

  # Explicit Lane Width Imputation
  ffilled_width = new_df.groupby(rt_unique, sort=False)[lane_width].ffill()
  bfilled_width = new_df.groupby(rt_unique, sort=False)[lane_width].bfill()
  new_df[lane_width] = ffilled_width.fillna(bfilled_width)

  # Explicit Traffic Count Imputation
  ffilled_traffic = new_df.groupby(rt_unique, sort=False)[traffic_last_count].ffill()
  bfilled_traffic = new_df.groupby(rt_unique, sort=False)[traffic_last_count].bfill()
  new_df[traffic_last_count] = ffilled_traffic.fillna(bfilled_traffic)

  new_df = guess_number_of_lanes(new_df, rt_unique, number_of_lanes, lanes_number_cardinal, lanes_total_number_driving)
  new_df = guess_median_type_of_roadway()

  return new_df
'''

def guess_field(new_df, rt_unique, field):
  new_df[field] = pd.to_numeric(new_df[field], errors='coerce')

  # Look to next non-NaN Row above for a value assuming 'rt_unique' is the same
  ffilled = new_df.groupby(rt_unique, sort=False)[field].ffill()
  
  # Look to next non-NaN Row below for a value assuming 'rt_unique' is the same
  bfilled = new_df.groupby(rt_unique, sort=False)[field].bfill()
 
  # Place ffilled values in 'speed' col, but where ffill found NaN, instead use bfill 
  new_df[field] = ffilled.fillna(bfilled)

  return new_df

def guess_number_of_lanes(new_df, rt_unique, number_of_lanes, lanes_number_cardinal, lanes_total_number_driving): # ANCHOR // REFACTOR
  conditions = [
    new_df['Median_type'].isin([1, 2, 3, 4, 5, 6, 7, 9, 12, 15]), # Divided
    new_df['Median_type'].isin([8, 10, 11, 13, 14]) # Undivided 
  ]

  choices = [new_df[lanes_number_cardinal], new_df[lanes_total_number_driving]]

  new_df[number_of_lanes] = np.select(conditions, choices, default=np.nan)

  ffilled = new_df.groupby(rt_unique, sort=False)[number_of_lanes].ffill()
  bfilled = new_df.groupby(rt_unique, sort=False)[number_of_lanes].bfill()

  new_df[number_of_lanes] = ffilled.fillna(bfilled)

  return new_df

def guess_median_type_of_roadway(new_df): 
  # use Carriageway to choose Median_Type_of_Roadway if it is blank
  blanks = new_df['Median_Type_of_Roadway'].isna()
  carriageway = new_df['Carriageway']

  new_df.loc[blanks & (carriageway >=3), 'Median_Type_of_Roadway'] = 'Undivided'
  new_df.loc[blanks & (carriageway <3), 'Median_Type_of_Roadway'] = 'Divided'

  return new_df
  
# Converts several field values to ViDA code for 'Not applicable' if no 'Intersection type'
def intersection_checks():
  mask_intersection_type = vida_batch['Intersection_type'] == 12 
  vida_batch.loc[mask_intersection_type, 'Intersecting_road_volume'] = 7
  vida_batch.loc[mask_intersection_type, 'Intersection_quality'] = 3
  vida_batch.loc[mask_intersection_type, 'Intersection_channelisation'] = 1
#  vida_batch.loc[mask_intersection_type, 'Traffic_Last_Count'] = 7 # 'spatial' name for 'Vehicle flow (AADT)'

###################################################################################################################
# EXTRA ViDA VALIDATION FORMATTING
###################################################################################################################

# During Option 2, Add in blank Lat/Long cols at end of table, for ViDA Validation
def add_lat_long_cols(new_df):
  df = new_df[0] # 1

  for col in ("Latitude", "Longitude"): # 2
    df.insert(len(df.columns), col, np.nan, allow_duplicates=True) # 3

  return new_df
## NOTES:
'''
- 1 Shared reference mutation: Because df points to new_df[0] without .copy(), any DataFrame held elsewhere with that same reference is also modified in place.
- 2 Duplicate column indexing: Downstream code indexing df['Latitude'] will get a two-column DataFrame instead of a single Series; use df.iloc[:, -2] and df.iloc[:, -1] when targeting the appended columns by position.
- 3 df.insert(loc, column, value, allow_duplicates=True/False)
'''

def format_distance(new_df): # ANCHOR // WORKING // Trying to remove trailing .0's, e.g. 4.0 -> 4, but keep other FLOATS
  ...


###################################################################################################################
# FUNCTION CALLS FOR 'convert spatial' // ANCHOR // SECTION
###################################################################################################################

if file_format == 'convert_spatial':
  # dummy defs
  coder_name()
  road_survey_date()
  landmark()

  # defaults defs
  coding_date()
  section()
  motorcycle_percentile()
  roads_that_cars_can_read()
  star_rating_and_annual_fatality()

  # real defs
  area_type()
  speed_limit() 
  motorcycle_speed_limit() 
  differential_speed_limits()
  lane_width()
  vehicle_flow()
  intersecting_road_volume()
  truck_speed_limit()
  operating_speed_85th()
  operating_speed_mean()
  number_of_lanes() 

  # shore up loose-ends
  intersection_checks()

###################################################################################################################  
# EXPORT BASED ON 'OPTIONS' AT PROGRAM START // ANCHOR // SECTION
###################################################################################################################

# Create new filename for export 
new_filename = user_input.split('.')[0]

# Option '1'; exports 1 Missing Cell Log for the Spatial file selected
if file_format == 'check_spatial':
  print('check spatial')
  new_df = logs(input_batch, input_batch.keys())
  new_df['Row'] = new_df['Row'] + 2 # Offset Index from 0 so Rows show up properly in Log when referencing original Input File

  new_df.to_csv(f'OPTION1-checkSpatial--{new_filename}--LOG-MISSING-CELLS.csv', index=False)

# Option '2'; exports 2 files, 1 in ViDA format, 1 a Missing Cell Log
if file_format == 'convert_spatial':
  print('convert spatial')
  new_df = conversion_csv() # Returns 'new_df' with ViDA or Spatial cols in [0] and 'log_missing' in [1]
  new_df = add_lat_long_cols(new_df)
  #new_df = format_distance(new_df)
  new_df[1]['Row'] = new_df[1]['Row'] + 2 # Offset Index from 0 so Rows show up properly in Log when referencing original Input File

  new_df[0].to_csv(f'OPTION2-convertSpatial--{new_filename}--CODED-FOR-ViDA.csv', index=False, lineterminator="\r\n", encoding="utf-8") 
  new_df[1].to_csv(f'OPTION2-convertSpatial--{new_filename}--LOG-MISSING-CELLS.csv', index=False)

# Option '3'; removes unnecessary Cols for fixing Missed, Errors, etc.
if file_format == 'clean_spatial':
  print('clean spatial')
  clean_spatial_df = clean_spatial()
  clean_spatial_df.to_csv(f'OPTION3-cleanSpatial--{new_filename}--WORK-FILE.csv', index=False)

# Option '4'; create Missing CSV from Input CSV 'user_input'
if file_format == 'create_missing_csv':
  print(f'create missing csv from {user_input}')
  missing_only_csv = create_missing_csv() 
  missing_only_csv.to_csv(f'OPTION4-createMissing--{new_filename}.csv', index=False)

# Option '5'; strip Missing rows from ViDA
if file_format == 'strip_missing':
  print(f'strip missing rows from ViDA.')
  stripped_of_missing_csv = strip_missing()
  stripped_of_missing_csv.to_csv(f'OPTION5-stripMissing--{new_filename}.csv', index=False)

# Option '6'; guess missing using prev/proc RT_UNIQUE
if file_format == 'guess_missing':
  print(f'guess missing \'speed\' and \'lane width\' fields using prev/proc RT_UNIQUE.')
  print('under construction')
  guessed_csv = guess_missing()
  guessed_csv.to_csv(f'OPTION6-guessMissing--{new_filename}.csv', index=False)

## ANCHOR // END_OF_FILE

###################################################################################################################
# PLAYGROUND // ANCHOR // SECTION
###################################################################################################################
'''
# trying to setup terminal feature for --test, --help, etc.
parser = argparse.argumentparser()
parser.add_argument("--test")
args = parser.parse_args()
'''

spatial_cols = [
  'Coder name',
  'Coding date',
  'Road survey date',
  'Image reference',
  'Road name',
  'Section',
  'Distance',
  'Length',
  'Latitude',
  'Longitude',
  'Landmark',
  'Comments',
  'Carriageway',
  'Upgrade cost',
  'Motorcycle observed flow',
  'Bicycle observed flow',
  'Pedestrian observed flow across the road',
  'Pedestrian observed flow along the road driver-side',
  'Pedestrian observed flow along the road passenger-side',
  'Land use - driver-side',
  'Land use - passenger-side',
  'Area type',
  'Speed limit',
  'Motorcycle speed limit',
  'Truck speed limit',
  'Differential speed limits',
  'Median type',
  'Centreline rumble strips',
  'Roadside severity - driver-side distance',
  'Roadside severity - driver-side object',
  'Roadside severity - passenger-side distance',
  'Roadside severity - passenger-side object',
  'Shoulder rumble strips',
  'Paved shoulder - driver-side',
  'Paved shoulder - passenger-side',
  'Intersection type',
  'Intersection channelisation',
  'Intersecting road volume',
  'Intersection quality',
  'Property access points',
  'Number of lanes',
  'Lane width',
  'Curvature',
  'Quality of curve',
  'Grade',
  'Road condition',
  'Skid resistance / grip',
  'Delineation',
  'Street lighting',
  'Pedestrian crossing facilities - inspected road',
  'Pedestrian crossing quality',
  'Pedestrian crossing facilities - intersecting road',
  'Pedestrian fencing',
  'Speed management / traffic calming',
  'Vehicle parking',
  'Sidewalk - driver-side',
  'Sidewalk - passenger-side',
  'Service road',
  'Facilities for motorised two wheelers',
  'Facilities for bicycles',
  'Roadworks',
  'Sight distance',
  'Vehicle flow (AADT)',
  'Motorcycle %',
  'Pedestrian peak hour flow across the road',
  'Pedestrian peak hour flow along the road driver-side',
  'Pedestrian peak hour flow along the road passenger-side',
  'Bicycle peak hour flow',
  'Operating Speed (85th percentile)',
  'Operating Speed (mean)',
  'Roads that cars can read',
  'Vehicle Occupant Star Rating Policy Target',
  'Motorcycle Star Rating Policy Target',
  'Pedestrian Star Rating Policy Target',
  'Bicycle Star Rating Policy Target',
  'Annual Fatality Growth Multiplier',
  'School zone warning',
  'School zone crossing supervisor',
]

'''
# spatial_cols

  'OBJECTID'
  'Join_Count'
  'DISTANCE2'
  'TARGET_FID'
  'Coder_name'
  'Coding_date'
  'Road_survey_date'
  'Image_reference'
  'Road_name'
  'Section'
  'Distance'
  'Length'
  'Latitude'
  'Longitude'
  'Landmark'
  'Comments'
  'Carriageway'
  'Upgrade_cost'
  'Motorcycle_observed_flow'
  'Bicycle_observed_flow'
  'Pedestrian_observed_flow_across_the_road'
  'Pedestrian_observed_flow_along_the_road_driver_side'
  'Pedestrian_observed_flow_along_the_road_passenger_side'
  'Land_use___driver_side'
  'Land_use___passenger_side'
  'Area_type'
  'Speed_limit'
  'Speed_Limit_Posted_MPH'
  'Motorcycle_speed_limit'
  'Truck_speed_limit'
  'Differential_speed_limits'
  'Median_type'
  'Centreline_rumble_strips'
  'Roadside_severity___driver_side_distance'
  'Roadside_severity___driver_side_object'
  'Roadside_severity___passenger_side_distance'
  'Roadside_severity___passenger_side_object'
  'Shoulder_rumble_strips'
  'Paved_shoulder___driver_side'
  'Paved_shoulder___passenger_side'
  'Intersection_type'
  'Intersection_channelisation'
  'Intersecting_road_volume'
  'Intersection_quality'
  'Property_access_points'
  'Number_of_lanes'
  'Lane_width'
  'Curvature'
  'Quality_of_curve'
  'Grade'
  'Road_condition'
  'Skid_resistance___grip'
  'Delineation'
  'Street_lighting'
  'Pedestrian_crossing_facilities___inspected_road'
  'Pedestrian_crossing_quality'
  'Pedestrian_crossing_facilities___intersecting_road'
  'Pedestrian_fencing'
  'Speed_management___traffic_calming'
  'Vehicle_parking'
  'Sidewalk___driver_side'
  'Sidewalk___passenger_side'
  'Service_road'
  'Facilities_for_motorised_two_wheelers'
  'Facilities_for_bicycles'
  'Roadworks'
  'Sight_distance'
  'Vehicle_flow__AADT_'
  'Motorcycle__'
  'Pedestrian_peak_hour_flow_across_the_road'
  'Pedestrian_peak_hour_flow_along_the_road_driver_side'
  'Pedestrian_peak_hour_flow_along_the_road_passenger_side'
  'Bicycle_peak_hour_flow'
  'Operating_Speed__85th_percentile_'
  'Operating_Speed__mean_'
  'Roads_that_cars_can_read'
  'Vehicle_Occupant_Star_Rating_Policy_Target'
  'Motorcycle_Star_Rating_Policy_Target'
  'Pedestrian_Star_Rating_Policy_Target'
  'Bicycle_Star_Rating_Policy_Target'
  'Annual_Fatality_Growth_Multiplier'
  'School_zone_warning'
  'School_zone_crossing_supervisor'
  'Smoothed_Section_ID'
  'Vehicle_SRS_Run_Off_LOC_Driver_Side'
  'Vehicle_SRS_Run_Off_LOC_Passenger_Side'
  'Vehicle_SRS_Head_On_LOC'
  'Vehicle_SRS_Head_On_Overtaking'
  'Vehicle_SRS_Intersection'
  'Vehicle_SRS_Property_Access'
  'Vehicle_SRS_Total'
  'Vehicle_SRS_Total_Smoothed'
  'Vehicle_Star_Rating_Raw'
  'Vehicle_Star_Rating_Smoothed'
  'Motorcyclist_SRS_Run_Off_LOC_Driver_Side'
  'Motorcyclist_SRS_Run_Off_Passenger_Side'
  'Motorcyclist_SRS_Head_On_LOC'
  'Motorcyclist_SRS_Head_On_Overtaking'
  'Motorcyclist_SRS_Intersection'
  'Motorcyclist_SRS_Property_Access'
  'Motorcyclist_SRS_Along'
  'Motorcyclist_SRS_Total'
  'Motorcyclist_SRS_Total_Smoothed'
  'Motorcyclist_Star_Rating_Raw'
  'Motorcyclist_Star_Rating_Smoothed'
  'Pedestrian_SRS_Along'
  'Pedestrian_SRS_Crossing_Intersecting_Road'
  'Pedestrian_SRS_Crossing_Inspected_Road'
  'Pedestrian_SRS_Total'
  'Pedestrian_SRS_Total_Smoothed'
  'Pedestrian_Star_Rating_Raw'
  'Pedestrian_Star_Rating_Smoothed'
  'Bicyclist_SRS_Along'
  'Bicyclist_SRS_Intersection'
  'Bicyclist_SRS_Run_Off'
  'Bicyclist_SRS_Total'
  'Bicyclist_SRS_Total_Smoothed'
  'Bicyclist_Star_Rating_Raw'
  'Bicyclist_Star_Rating_Smoothed'
  'Route_Unique_Identifier'
  'Length_1'
  'Type_Operation_Code'
  'Begin_Milepoint'
  'End_Milepoint'
  'Road_Name_1'
  'Ownership_Status'
  'Last_Update_Date'
  'Extraction_Date'
  'Route'
  'County_Number'
  'Route_Prefix'
  'Route_Number'
  'Route_Suffix'
  'Route_Section'
  'Route_Type'
  'Route_Label'
  'Road_Shield_Label'
  'County_Name'
  'Route_Unique_Identifier_Web'
  'City_Name'
  'District'
  'Mid_Milepoint'
  'Length_Miles_DMI'
  'Length_Feet_DMI'
  'Access_Control_Type'
  'Appalachian_Hwy_Route_Sequence'
  'Appalachian_Hwy_Begin_Descripti'
  'Appalachian_Hwy_Corridor'
  'Appalachian_Hwy_Section_Length_'
  'Appalachian_Hwy_End_Description'
  'Appalachian_Hwy_Section_ID'
  'Appalachian_Hwy_Roadway_Status'
  'Coal_Haul_Annual_Tons_Cardinal'
  'Coal_Haul_Annual_Tons_NonCardin'
  'Extended_Weight_System'
  'Forest_Hwy_Route_Description'
  'Forest_Hwy_Route_Number'
  'Forest_Hwy_Route_Sequence'
  'Forest_Hwy_System'
  'Forest_Hwy_Road'
  'Federal_System_Route_Descriptio'
  'Enhanced_National_Hwy_System'
  'Functional_Class'
  'National_Hwy_System'
  'Federal_System_Roadway_Status'
  'Strategic_Hwy_Network'
  'National_Hwy_System_Terminal'
  'Urban_Area_Census'
  'Government_Level'
  'Grade_Absolute_Difference'
  'Grade_Class'
  'Grade_Direction'
  'Grade_Percent'
  'Grade_Incoming'
  'Grade_Outgoing'
  'Horizontal_Curve_Class'
  'Horizontal_Curve_Degree'
  'Horizontal_Curve_Direction'
  'Horizontal_Curve_SuperElevation'
  'Horizontal_Curve_SuperElevati_1'
  'Freight_Network_KY_Designation'
  'Lanes_Total_Number_Driving'
  'Lane_Width_Feet'
  'Lanes_Number_Cardinal'
  'Lanes_Number_NonCardinal'
  'Median_Barrier_Type'
  'Median_Type_1'
  'Median_Width_Feet'
  'Median_Type_of_Roadway'
  'NATL_Freight_Critical_Corridor_'
  'NATL_Freight_Designation'
  'NATL_Truck_Network_Commercial_V'
  'NATL_Truck_Network_Route_Descri'
  'NATL_Truck_Network_Route_Sequen'
  'Shoulder_Type_Cardinal_Right'
  'Shoulder_Width_Feet_Cardinal_Ri'
  'Shoulder_Surface_Width_Feet_Car'
  'Shoulder_Type_Cardinal_Left'
  'Shoulder_Width_Feet_Cardinal_Le'
  'Shoulder_Surface_Width_Feet_C_1'
  'Shoulder_Type_NonCardinal_Left'
  'Shoulder_Width_Feet_NonCardinal'
  'Shoulder_Surface_Width_Feet_Non'
  'Shoulder_Type_NonCardinal_Right'
  'Shoulder_Width_Feet_NonCardin_1'
  'Shoulder_Surface_Width_Feet_N_1'
  'Speed_Limit_Official_Order'
  'Speed_Limit_Posted_MPH'
  'State_System_Proposed_Deletion'
  'State_System_Classification'
  'State_System_Toll_Road'
  'Traffic_ADT_Station'
  'Traffic_ADT_Station_Type'
  'Traffic_Last_Count'
  'Traffic_Last_Count_Year'
  'Traffic_ADT_Source'
  'Truck_Weight_Route_Description'
  'Truck_Weight_Route_Sequence'
  'Truck_Weight_Limit_Class'
  'Snow_Ice_Priority_Route_Type'
  'Surface_Type'
  'Type_Operation'
  'Process_BMP'
  'Process_EMP'

'''
