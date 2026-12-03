Independent Clean-Clone and Frontend Verification

Tester: Jeimy Rodriguez
Testing dates: December 2–3, 2026
Project: RoomRadar P3

1. Testing Environment
Operating system: macOS
Editor: Visual Studio Code
Browser: Google Chrome
Git: 2.50.1
Homebrew: 6.0.21
Python: 3.12.16
PostgreSQL: 17.12
Pytest: 9.2.0

2. Testing Configuration
These branches were sed during independent verification:
    - Backend: 4d85fbdfcbe3c57da56ee1ee057bf5b51e2947e8
    - PR #39 frontend: 1d4a91d0463a181a256a13eb19a16f79489a49a2
    - Integration baseline: feae68b5d4c6a758bce10bd4a59f33152e685662

A temporary local branch, review/combined39, I created from the integration baseline. The corrected src/roomradar/static/app.js was copied from PR #39 to verify frontend corrections with the working backend.

3. MacOs setup Verification
The windows setup instruction were adapted for macOs.Python 3.12 and PostgreSQL 17 were installed using Homebrew. A Python virtual environment was created, project dependencies were installed, and separate developement and testing were created and configured.

The initial database seeding inserted four demonstration rooms. Repeating the initialization inserted zero additional rooms, confirming duplicate prevention.

The application server open succesfully using Uvicorn

4. Manual Verification Results
    - Test : Observed Result : Outcome
    - Room Browing : All 4 demonstration room displayed : PASS
    - Room Details : room identifier, building, capacity, amenities and status displayed : PASS
    - Building filter : Mached only building rooms displayed : PASS
    - Min capacity Filter : rooms meeting minimum capacity displayed : PASS
    - Whiteboard filter: Matching rooms included and nonmatching room excluded : PASS
    - Empty Reporting : Catalog and details updated to Reported Empty : PASS
    - Occupied reporting : Catalog and details updated to Reported Occupied : PASS
    - Report Persistence : Status and timestamp preserved after browser refresh : PASS
    - Database report storage : Submitted reports found in PostgreSQL : PASS
    - Expired occupancy : Expired report displayed as unknown when the time was up: PASS
    - Timestamp reservation : Last reported timestamp remained visible after expiration : PASS
    - Automatic expiration : xpected final status observed; uninterrupted transition not confirmed : PARTIAL
    - Keyboard operation : Room selection, report submission, closing and focus restoration worked : PASS
    - Mobile view: Layout displayed 375 x 667 : PASS
    - Tablet view: Layout displayed 768 x 1024 : PASS
    - Destop view: layout displayed 1440 x 900 : PASS
    - Previous room details correction : Details panel closed after applying a filter in the combined configuration : PASS
    - Slow network request : Nine API request HTTP 200 under slow 4G : PASS
    - Rapid room selection : Final selected room details were correclty displayed with last room that was picked : PASS
    - Deliberately out of order responses : it was not established : NOT VERFIED

5. Defects and Observations

    - Missing API Integration: When testing PR #39 independently, the frontend loaded successfully, but requests to /api/rooms returned HTTP 404 Not Found. Testing continued using the combined frontend/backend integration branch.

    - Previous Room Details Remained Visible:On the original integration branch, selecting DEMO-C-301 and applying the Demo Building A filter left the previous room details visible. The correction was independently retested using the temporary combined configuration. The details panel closed correctly after applying the filter.

6. Automated Verification:
Command executed:
    python -m pytest tests/ -v

- Test category -> Passed Digit 
Catalog test ->             9
Error handeling test ->     4
Repository test ->          8
Occupancy status test ->    6 
TOTAL:                      27

Results: It passed 27 test, subtest passed: 16 

7. Conclusions and Limitations 

Core room browsing, filtering, reporting, persistence, keyboard operations and responsive layouts were verified. All 27 automated tests passed.


8. AI Assistance

CHATGPT assisted with adapting the setup commands for macOS, interpreting test results, explaning problems I had in terminal it will tell me where I went wrong, and trouble shooting verification issues. I executed the commands, performed browser test and captured the verification evidence.





