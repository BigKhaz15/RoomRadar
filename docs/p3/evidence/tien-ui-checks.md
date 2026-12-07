# Tien Nguyen — UI Test Record

**Environment:** Windows desktop, Google Chrome  
**Test page:** `dev-mock.html`  
**Test type:** Frontend testing with mock API responses

## Test Results

| Feature checked | Result |
|---|---|
| Room list displays sample rooms | PASS |
| Room details display when a room is selected | PASS |
| Building filter | PASS |
| Minimum capacity filter | PASS |
| Amenity filter | PASS |
| Clear filters | PASS |
| No matching rooms message | PASS |
| Active occupancy reports display the correct status | PASS |
| Rooms without reports display `Unknown` and `No reports yet` | PASS |
| Expired reports display `Unknown` while retaining the report timestamp | PASS |
| Occupancy status updates after submitting an Empty or Occupied report | PASS |
| Keyboard navigation and interaction | PASS |

## Overall Result

All listed frontend checks passed using the development mock page and sample data. The mock page simulates API responses and allows the frontend behavior to be tested independently of the live backend.

**Note:** These results verify the frontend against mock responses. They do not establish successful end-to-end integration with the live backend.