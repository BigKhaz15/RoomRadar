"use strict";
// DEV-ONLY mock of the /api/rooms* contract for manual UI testing.
// Not part of the shipped application; do not reference from index.html.

const MOCK_ROOMS = [
  {
    room_identifier: "DEMO-A-101",
    building: "Demo Building A",
    capacity: 4,
    amenities: ["Whiteboard"],
    expiryWindowMs: 60 * 60 * 1000,
    latestReport: { observation: "Empty", submissionTime: new Date(), acceptanceOrder: 1 },
  },
  {
    room_identifier: "DEMO-A-102",
    building: "Demo Building A",
    capacity: 2,
    amenities: ["Projector"],
    // Short window so you can watch it flip to Unknown without waiting an hour.
    expiryWindowMs: 15 * 1000,
    latestReport: { observation: "Occupied", submissionTime: new Date(), acceptanceOrder: 2 },
  },
  {
    room_identifier: "DEMO-B-201",
    building: "Demo Building B",
    capacity: 10,
    amenities: ["Whiteboard", "Video conferencing"],
    expiryWindowMs: 60 * 60 * 1000,
    latestReport: null,
  },
  {
    room_identifier: "DEMO-B-202",
    building: "Demo Building B",
    capacity: 6,
    amenities: [],
    expiryWindowMs: 60 * 60 * 1000,
    latestReport: {
      observation: "Occupied",
      submissionTime: new Date(Date.now() - 2 * 60 * 60 * 1000),
      acceptanceOrder: 3,
    },
  },
];

let nextAcceptanceOrder = 10;

// One-shot failure injection for manual testing of report submission
// error handling. Use from the browser console, e.g.:
//   mockControls.failNextReportAs("network")   // fetch rejects, but the
//                                               // report still "commits"
//                                               // server-side — tests that
//                                               // the UI does not claim
//                                               // failure when the outcome
//                                               // is actually unknown.
//   mockControls.failNextReportAs("storage")   // 503, nothing committed
//   mockControls.failNextReportAs("internal")  // 500, nothing committed
//   mockControls.failNextReportAs("notfound")  // 404, nothing committed
//   mockControls.clearFailure()
let nextReportFailureMode = null;

window.mockControls = {
  failNextReportAs(mode) {
    nextReportFailureMode = mode;
    console.info(`[dev-mock] next report submission will simulate: ${mode}`);
  },
  clearFailure() {
    nextReportFailureMode = null;
    console.info("[dev-mock] report failure simulation cleared");
  },
  // Rewrites a room's active report so it expires `seconds` from now.
  // After calling this, re-fetch the room (close and reopen its detail
  // panel, or trigger a visibilitychange) so the client picks up the new
  // remaining_seconds and reschedules its own expiration timer — this
  // only changes the server-side mock state, not any timer already
  // running in the browser tab.
  expireRoomIn(roomIdentifier, seconds) {
    const room = findRoom(roomIdentifier);
    if (!room || !room.latestReport) {
      console.warn(`[dev-mock] ${roomIdentifier} has no active report to expire`);
      return;
    }
    room.expiryWindowMs = seconds * 1000;
    room.latestReport.submissionTime = new Date();
    console.info(`[dev-mock] ${roomIdentifier} will now expire in ${seconds}s from a fresh fetch`);
  },
};

function deriveOccupancy(room, now) {
  const report = room.latestReport;
  if (!report) {
    return { label: "Unknown", latest_report_time: null, expires_at: null, remaining_seconds: 0 };
  }

  const expiresAt = new Date(report.submissionTime.getTime() + room.expiryWindowMs);
  const remainingMs = expiresAt.getTime() - now.getTime();
  const latestReportTime = report.submissionTime.toISOString();
  const expiresAtIso = expiresAt.toISOString();

  if (remainingMs <= 0) {
    return { label: "Unknown", latest_report_time: latestReportTime, expires_at: expiresAtIso, remaining_seconds: 0 };
  }

  const label = report.observation === "Empty" ? "Reported Empty" : "Reported Occupied";
  return {
    label,
    latest_report_time: latestReportTime,
    expires_at: expiresAtIso,
    remaining_seconds: remainingMs / 1000,
  };
}

function toRoomView(room, now) {
  return {
    room_identifier: room.room_identifier,
    building: room.building,
    capacity: room.capacity,
    amenities: room.amenities,
    occupancy: deriveOccupancy(room, now),
  };
}

function jsonResponse(status, body) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "content-type": "application/json" },
  });
}

function errorResponse(status, code, message) {
  return jsonResponse(status, { error: { code, message } });
}

function findRoom(roomIdentifier) {
  return MOCK_ROOMS.find((room) => room.room_identifier === roomIdentifier);
}

async function handleListRooms(url) {
  const now = new Date();
  const building = url.searchParams.get("building");
  const amenity = url.searchParams.get("amenity");
  const minimumCapacityRaw = url.searchParams.get("minimum_capacity");
  const minimumCapacity = minimumCapacityRaw !== null ? Number(minimumCapacityRaw) : null;

  let rooms = MOCK_ROOMS.slice();
  if (building) {
    rooms = rooms.filter((room) => room.building === building);
  }
  if (amenity) {
    rooms = rooms.filter((room) => room.amenities.includes(amenity));
  }
  if (minimumCapacity !== null) {
    rooms = rooms.filter((room) => room.capacity >= minimumCapacity);
  }

  rooms.sort((a, b) => a.room_identifier.localeCompare(b.room_identifier));

  return jsonResponse(200, {
    rooms: rooms.map((room) => toRoomView(room, now)),
    server_time: now.toISOString(),
  });
}

async function handleGetRoom(roomIdentifier) {
  const room = findRoom(roomIdentifier);
  if (!room) {
    return errorResponse(404, "ROOM_NOT_FOUND", "The selected room does not exist.");
  }
  const now = new Date();
  return jsonResponse(200, { room: toRoomView(room, now), server_time: now.toISOString() });
}

async function handleGetOccupancy(roomIdentifier) {
  const room = findRoom(roomIdentifier);
  if (!room) {
    return errorResponse(404, "ROOM_NOT_FOUND", "The selected room does not exist.");
  }
  const now = new Date();
  return jsonResponse(200, {
    room_identifier: room.room_identifier,
    occupancy: deriveOccupancy(room, now),
    server_time: now.toISOString(),
  });
}

async function handleSubmitReport(roomIdentifier, requestBody) {
  const room = findRoom(roomIdentifier);
  if (!room) {
    return errorResponse(404, "ROOM_NOT_FOUND", "The selected room does not exist.");
  }

  const failureMode = nextReportFailureMode;
  nextReportFailureMode = null;

  if (failureMode === "network") {
    // Simulate the request actually committing on the server, but the
    // browser never seeing the response (dropped connection, etc.).
    room.latestReport = {
      observation: JSON.parse(requestBody).observation,
      submissionTime: new Date(),
      acceptanceOrder: nextAcceptanceOrder++,
    };
    throw new TypeError("Failed to fetch (simulated network failure)");
  }
  if (failureMode === "storage") {
    return errorResponse(503, "STORAGE_UNAVAILABLE", "Storage is temporarily unavailable.");
  }
  if (failureMode === "internal") {
    return errorResponse(500, "INTERNAL_ERROR", "An unexpected server error occurred.");
  }
  if (failureMode === "notfound") {
    return errorResponse(404, "ROOM_NOT_FOUND", "The selected room does not exist.");
  }

  let parsedBody;
  try {
    parsedBody = JSON.parse(requestBody);
  } catch (err) {
    return errorResponse(422, "VALIDATION_ERROR", "The request contains invalid fields or values.");
  }

  const allowedKeys = Object.keys(parsedBody || {});
  const observation = parsedBody ? parsedBody.observation : undefined;
  const isValidObservation = observation === "Empty" || observation === "Occupied";
  if (allowedKeys.length !== 1 || allowedKeys[0] !== "observation" || !isValidObservation) {
    return errorResponse(422, "VALIDATION_ERROR", "Observation must be Empty or Occupied.");
  }

  const now = new Date();
  room.latestReport = {
    observation,
    submissionTime: now,
    acceptanceOrder: nextAcceptanceOrder++,
  };

  return jsonResponse(201, {
    message: "Report accepted",
    room_identifier: room.room_identifier,
    accepted_report: {
      observation: room.latestReport.observation,
      submission_time: now.toISOString(),
      acceptance_order: room.latestReport.acceptanceOrder,
    },
    occupancy: deriveOccupancy(room, now),
    server_time: now.toISOString(),
  });
}

const originalFetch = window.fetch.bind(window);

window.fetch = async function mockFetch(input, init) {
  const url = new URL(typeof input === "string" ? input : input.url, window.location.href);

  if (!url.pathname.startsWith("/api/rooms")) {
    return originalFetch(input, init);
  }

  // Simulate realistic network latency.
  await new Promise((resolve) => setTimeout(resolve, 150));

  if (url.pathname === "/api/rooms" && (!init || init.method === undefined || init.method === "GET")) {
    return handleListRooms(url);
  }

  const occupancyMatch = url.pathname.match(/^\/api\/rooms\/([^/]+)\/occupancy$/);
  if (occupancyMatch) {
    return handleGetOccupancy(decodeURIComponent(occupancyMatch[1]));
  }

  const reportsMatch = url.pathname.match(/^\/api\/rooms\/([^/]+)\/reports$/);
  if (reportsMatch && init && init.method === "POST") {
    return handleSubmitReport(decodeURIComponent(reportsMatch[1]), init.body);
  }

  const roomMatch = url.pathname.match(/^\/api\/rooms\/([^/]+)$/);
  if (roomMatch) {
    return handleGetRoom(decodeURIComponent(roomMatch[1]));
  }

  return errorResponse(404, "ROOM_NOT_FOUND", "The selected room does not exist.");
};

console.info(
  "[dev-mock] window.fetch is stubbed for /api/rooms*. Rooms: " +
    MOCK_ROOMS.map((room) => room.room_identifier).join(", ")
);
