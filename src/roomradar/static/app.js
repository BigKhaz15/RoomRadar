"use strict";

const responseStartedAt = new WeakMap();

async function timedFetch(...args) {
  const startedAt = performance.now();
  const response = await fetch(...args);
  responseStartedAt.set(response, startedAt);
  return response;
}

async function readTimedBody(response) {
  const body = await response.json();
  const startedAt = responseStartedAt.get(response);
  if (startedAt === undefined) return body;

  // Conservatively deduct the full request duration. This can expire a
  // label slightly early, but never grants extra lifetime for a slow response.
  const elapsedSeconds = Math.max(
    0,
    (performance.now() - startedAt) / 1000
  );

  function adjust(occupancy) {
    if (!occupancy) return;
    occupancy.remaining_seconds = Math.max(
      0,
      occupancy.remaining_seconds - elapsedSeconds
    );
    if (occupancy.remaining_seconds === 0) {
      occupancy.label = "Unknown";
    }
  }

  if (Array.isArray(body.rooms)) {
    body.rooms.forEach((room) => adjust(room.occupancy));
  }
  if (body.room) adjust(body.room.occupancy);
  adjust(body.occupancy);
  return body;
}

const roomsListEl = document.getElementById("rooms-list");
const roomsEmptyEl = document.getElementById("rooms-empty");
const roomsStatusEl = document.getElementById("rooms-status");
const roomItemTemplate = document.getElementById("room-item-template");

const filterForm = document.getElementById("filter-form");
const filterBuildingEl = document.getElementById("filter-building");
const filterCapacityEl = document.getElementById("filter-capacity");
const filterAmenityEl = document.getElementById("filter-amenity");
const filterClearButton = document.getElementById("filter-clear");

const detailSection = document.getElementById("room-detail");
const detailCloseButton = document.getElementById("detail-close");
const detailRoomIdentifierEl = document.getElementById("detail-room-identifier");
const detailBuildingEl = document.getElementById("detail-building");
const detailCapacityEl = document.getElementById("detail-capacity");
const detailAmenitiesEl = document.getElementById("detail-amenities");
const detailOccupancyLabelEl = document.getElementById("detail-occupancy-label");
const detailOccupancyTimingEl = document.getElementById("detail-occupancy-timing");
const reportEmptyButton = document.getElementById("report-empty-btn");
const reportOccupiedButton = document.getElementById("report-occupied-btn");
const reportStatusEl = document.getElementById("report-status");

let currentRoomIdentifier = null;
let detailRequestVersion = 0;
let occupancyRequestVersion = 0;
let roomsRequestVersion = 0;
let reportInFlight = false;
let expirationTimerId = null;
let amenityOptionsLoaded = false;
let lastFocusedRoomButton = null;
const roomListOccupancyEls = new Map();
const roomExpirations = new Map();

function clearRoomExpirations() {
  for (const entry of roomExpirations.values()) {
    clearTimeout(entry.timerId);
  }
  roomExpirations.clear();
}

function expireRoomIfDue(roomIdentifier) {
  const entry = roomExpirations.get(roomIdentifier);
  if (!entry || performance.now() < entry.deadline) {
    return;
  }

  clearTimeout(entry.timerId);
  roomExpirations.delete(roomIdentifier);
  updateListOccupancyLabel(roomIdentifier, "Unknown");

  if (
    currentRoomIdentifier === roomIdentifier &&
    !detailSection.hidden
  ) {
    detailOccupancyLabelEl.textContent = "Unknown";
  }
}

function trackRoomExpiration(roomIdentifier, occupancy) {
  const previous = roomExpirations.get(roomIdentifier);
  if (previous) {
    clearTimeout(previous.timerId);
    roomExpirations.delete(roomIdentifier);
  }

  updateListOccupancyLabel(roomIdentifier, occupancy.label);

  if (occupancy.remaining_seconds <= 0) {
    return;
  }

  const delay = Math.ceil(occupancy.remaining_seconds * 1000);
  const entry = {
    deadline: performance.now() + delay,
    timerId: null,
  };

  function checkDeadline() {
    if (roomExpirations.get(roomIdentifier) !== entry) {
      return;
    }

    const remaining = entry.deadline - performance.now();
    if (remaining > 0) {
      entry.timerId = setTimeout(checkDeadline, remaining);
    } else {
      expireRoomIfDue(roomIdentifier);
    }
  }

  roomExpirations.set(roomIdentifier, entry);
  entry.timerId = setTimeout(checkDeadline, delay);
}

function updateListOccupancyLabel(roomIdentifier, label) {
  const element = roomListOccupancyEls.get(roomIdentifier);
  if (element) {
    element.textContent = label;
  }
}

function showStatus(el, message, isError) {
  el.textContent = message;
  el.classList.toggle("status-error", Boolean(isError));
  el.hidden = !message;
}

function clearExpirationTimer() {
  if (expirationTimerId !== null) {
    clearTimeout(expirationTimerId);
    expirationTimerId = null;
  }
}

async function parseErrorMessage(response) {
  try {
    const body = await response.json();
    if (body && body.error && body.error.message) {
      return body.error.message;
    }
  } catch (err) {
    // Fall through to the generic message below.
  }
  return "Something went wrong. Please try again.";
}

function buildRoomsQuery() {
  const params = new URLSearchParams();
  const building = filterBuildingEl.value.trim();
  const amenity = filterAmenityEl.value.trim();
  const capacity = filterCapacityEl.value.trim();

  if (building) {
    params.set("building", building);
  }
  if (amenity) {
    params.set("amenity", amenity);
  }
  if (capacity) {
    params.set("minimum_capacity", capacity);
  }

  const query = params.toString();
  return query ? `?${query}` : "";
}

function populateAmenityOptions(rooms) {
  const amenities = new Set();
  for (const room of rooms) {
    for (const amenity of room.amenities) {
      amenities.add(amenity);
    }
  }

  const sorted = Array.from(amenities).sort((a, b) => a.localeCompare(b));
  for (const amenity of sorted) {
    const option = document.createElement("option");
    option.value = amenity;
    option.textContent = amenity;
    filterAmenityEl.appendChild(option);
  }
  amenityOptionsLoaded = true;
}

async function loadRooms() {
  const requestVersion = ++roomsRequestVersion;
  const query = buildRoomsQuery();

  closeRoomDetail();
  showStatus(roomsStatusEl, "Loading rooms...", false);
  roomsEmptyEl.hidden = true;
  roomsListEl.innerHTML = "";
  roomListOccupancyEls.clear();
  clearRoomExpirations();

  const isCurrent = () => requestVersion === roomsRequestVersion;

  try {
    const response = await timedFetch(`/api/rooms${query}`);
    if (!isCurrent()) return;

    if (!response.ok) {
      const message = await parseErrorMessage(response);
      if (isCurrent()) {
        showStatus(roomsStatusEl, message, true);
      }
      return;
    }

    const body = await readTimedBody(response);
    if (!isCurrent()) return;

    showStatus(roomsStatusEl, "", false);
    renderRoomsList(body.rooms);

    if (!amenityOptionsLoaded && query === "") {
      populateAmenityOptions(body.rooms);
    }
  } catch (err) {
    if (isCurrent()) {
      showStatus(
        roomsStatusEl,
        "Could not load rooms. Check your connection and try again.",
        true
      );
    }
  }
}

function renderRoomsList(rooms) {
  clearRoomExpirations();
  roomsListEl.innerHTML = "";
  roomListOccupancyEls.clear();

  if (rooms.length === 0) {
    roomsEmptyEl.hidden = false;
    return;
  }
  roomsEmptyEl.hidden = true;

  for (const room of rooms) {
    const fragment = roomItemTemplate.content.cloneNode(true);
    const button = fragment.querySelector(".room-item-button");
    const occupancyEl = fragment.querySelector(".room-item-occupancy");
    fragment.querySelector(".room-item-identifier").textContent = room.room_identifier;
    fragment.querySelector(".room-item-building").textContent = room.building;
    occupancyEl.textContent = room.occupancy.label;
    button.addEventListener("click", () => openRoomDetail(room.room_identifier, button));
    roomsListEl.appendChild(fragment);
    roomListOccupancyEls.set(room.room_identifier, occupancyEl);
    trackRoomExpiration(room.room_identifier, room.occupancy);
  }
}

async function openRoomDetail(roomIdentifier, triggerButton = null) {
  const requestVersion = ++detailRequestVersion;
  currentRoomIdentifier = roomIdentifier;
  lastFocusedRoomButton = triggerButton;

  // Hide the previous room while the selected room loads.
  detailSection.hidden = true;
  clearExpirationTimer();
  showStatus(reportStatusEl, "", false);
  showStatus(roomsStatusEl, "Loading room...", false);

  const isCurrent = () =>
    requestVersion === detailRequestVersion &&
    currentRoomIdentifier === roomIdentifier;

  try {
    const response = await timedFetch(
      `/api/rooms/${encodeURIComponent(roomIdentifier)}`
    );

    if (!isCurrent()) return;

    if (!response.ok) {
      const message = await parseErrorMessage(response);
      if (isCurrent()) {
        showStatus(roomsStatusEl, message, true);
      }
      return;
    }

    const body = await readTimedBody(response);
    if (!isCurrent()) return;

    showStatus(roomsStatusEl, "", false);
    renderRoomDetail(body.room);
    detailCloseButton.focus();
  } catch (err) {
    if (isCurrent()) {
      showStatus(
        roomsStatusEl,
        "Could not load the room. Check your connection and try again.",
        true
      );
    }
  }
}

function renderRoomDetail(room) {
  detailSection.hidden = false;
  detailRoomIdentifierEl.textContent = room.room_identifier;
  detailBuildingEl.textContent = room.building;
  detailCapacityEl.textContent = String(room.capacity);
  detailAmenitiesEl.textContent = room.amenities.length ? room.amenities.join(", ") : "None";

  renderOccupancy(room.occupancy);
}

function renderOccupancy(occupancy, roomIdentifier = currentRoomIdentifier) {
  clearExpirationTimer();
  detailOccupancyLabelEl.textContent = occupancy.label;
  updateListOccupancyLabel(roomIdentifier, occupancy.label);

  if (occupancy.latest_report_time) {
    const reportedAt = new Date(occupancy.latest_report_time).toLocaleString();
    detailOccupancyTimingEl.textContent = `Last reported: ${reportedAt}`;
  } else {
    detailOccupancyTimingEl.textContent = "No report yet.";
  }

  trackRoomExpiration(roomIdentifier, occupancy);
}

async function refreshCurrentOccupancy() {
  if (!currentRoomIdentifier || detailSection.hidden || reportInFlight) {
    return;
  }

  const roomIdentifier = currentRoomIdentifier;
  const selectionVersion = detailRequestVersion;
  const requestVersion = ++occupancyRequestVersion;

  try {
    const response = await timedFetch(
      `/api/rooms/${encodeURIComponent(roomIdentifier)}/occupancy`
    );

    if (!response.ok) return;

    const body = await readTimedBody(response);

    if (
      selectionVersion !== detailRequestVersion ||
      requestVersion !== occupancyRequestVersion ||
      currentRoomIdentifier !== roomIdentifier ||
      detailSection.hidden ||
      reportInFlight
    ) {
      return;
    }

    renderOccupancy(body.occupancy, roomIdentifier);
  } catch (err) {
    // Keep the existing display and its local expiration tracking.
  }
}

function closeRoomDetail() {
  detailRequestVersion++;
  clearExpirationTimer();
  currentRoomIdentifier = null;
  detailSection.hidden = true;
  showStatus(reportStatusEl, "", false);

  if (lastFocusedRoomButton) {
    lastFocusedRoomButton.focus();
    lastFocusedRoomButton = null;
  }
}

async function submitReport(observation) {
  if (!currentRoomIdentifier || detailSection.hidden || reportInFlight) {
    return;
  }

  const roomIdentifier = currentRoomIdentifier;
  const selectionVersion = detailRequestVersion;

  const isCurrent = () =>
    selectionVersion === detailRequestVersion &&
    currentRoomIdentifier === roomIdentifier &&
    !detailSection.hidden;

  reportInFlight = true;
  occupancyRequestVersion++;
  reportEmptyButton.disabled = true;
  reportOccupiedButton.disabled = true;
  showStatus(reportStatusEl, "Submitting report...", false);

  try {
    const response = await timedFetch(
      `/api/rooms/${encodeURIComponent(roomIdentifier)}/reports`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ observation }),
      }
    );

    if (!response.ok) {
      const message = await parseErrorMessage(response);
      if (isCurrent()) {
        showStatus(reportStatusEl, message, true);
      }
      return;
    }

    const body = await readTimedBody(response);

    // Update the submitting room's list entry even if selection changed.
    if (body.occupancy !== null) {
      trackRoomExpiration(roomIdentifier, body.occupancy);
    } else {
      const previous = roomExpirations.get(roomIdentifier);
      if (previous) {
        clearTimeout(previous.timerId);
        roomExpirations.delete(roomIdentifier);
      }
      updateListOccupancyLabel(roomIdentifier, "Status unavailable");
    }

    // Never apply this room's response to another selection.
    if (isCurrent()) {
      if (body.occupancy !== null) {
        showStatus(reportStatusEl, "Report accepted.", false);
        renderOccupancy(body.occupancy, roomIdentifier);
      } else {
        showStatus(
          reportStatusEl,
          "Report accepted. Current occupancy could not be refreshed. Reopen the room to check its status; do not resubmit.",
          false
        );

        const previous = roomExpirations.get(roomIdentifier);
        if (previous) {
          clearTimeout(previous.timerId);
          roomExpirations.delete(roomIdentifier);
        }

        detailOccupancyLabelEl.textContent = "Status unavailable";
        detailOccupancyTimingEl.textContent =
          "Your report was saved. Reopen the room to refresh its status.";
        updateListOccupancyLabel(roomIdentifier, "Status unavailable");
      }
    }
  } catch (err) {
    if (isCurrent()) {
      showStatus(
        reportStatusEl,
        "Could not confirm whether the report was received. Reload the room status before trying again.",
        true
      );
    }
  } finally {
    reportInFlight = false;
    reportEmptyButton.disabled = false;
    reportOccupiedButton.disabled = false;

    // If the user changed rooms during submission, refresh their
    // current selection instead of applying the old room's response.
    if (!isCurrent()) {
      refreshCurrentOccupancy();
    }
  }
}

filterForm.addEventListener("submit", (event) => {
  event.preventDefault();
  loadRooms();
});

filterClearButton.addEventListener("click", () => {
  filterForm.reset();
  loadRooms();
});

detailCloseButton.addEventListener("click", closeRoomDetail);
reportEmptyButton.addEventListener("click", () => submitReport("Empty"));
reportOccupiedButton.addEventListener("click", () => submitReport("Occupied"));

document.addEventListener("visibilitychange", () => {
  if (document.visibilityState === "visible") {
    for (const roomIdentifier of roomExpirations.keys()) {
      expireRoomIfDue(roomIdentifier);
    }
    refreshCurrentOccupancy();
  }
});

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && currentRoomIdentifier !== null) {
    closeRoomDetail();
    showStatus(roomsStatusEl, "", false);
  }
});

loadRooms();
