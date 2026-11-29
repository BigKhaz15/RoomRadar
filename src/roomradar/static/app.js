"use strict";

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
let expirationTimerId = null;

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

async function loadRooms() {
  showStatus(roomsStatusEl, "Loading rooms…", false);
  roomsEmptyEl.hidden = true;
  roomsListEl.innerHTML = "";

  let response;
  try {
    response = await fetch(`/api/rooms${buildRoomsQuery()}`);
  } catch (err) {
    showStatus(roomsStatusEl, "Could not reach the server. Check your connection and try again.", true);
    return;
  }

  if (!response.ok) {
    showStatus(roomsStatusEl, await parseErrorMessage(response), true);
    return;
  }

  const body = await response.json();
  showStatus(roomsStatusEl, "", false);
  renderRoomsList(body.rooms);
}

function renderRoomsList(rooms) {
  roomsListEl.innerHTML = "";

  if (rooms.length === 0) {
    roomsEmptyEl.hidden = false;
    return;
  }
  roomsEmptyEl.hidden = true;

  for (const room of rooms) {
    const fragment = roomItemTemplate.content.cloneNode(true);
    const button = fragment.querySelector(".room-item-button");
    fragment.querySelector(".room-item-identifier").textContent = room.room_identifier;
    fragment.querySelector(".room-item-building").textContent = room.building;
    fragment.querySelector(".room-item-occupancy").textContent = room.occupancy.label;
    button.addEventListener("click", () => openRoomDetail(room.room_identifier));
    roomsListEl.appendChild(fragment);
  }
}

async function openRoomDetail(roomIdentifier) {
  currentRoomIdentifier = roomIdentifier;
  clearExpirationTimer();
  showStatus(reportStatusEl, "", false);

  let response;
  try {
    response = await fetch(`/api/rooms/${encodeURIComponent(roomIdentifier)}`);
  } catch (err) {
    showStatus(roomsStatusEl, "Could not reach the server. Check your connection and try again.", true);
    return;
  }

  if (!response.ok) {
    showStatus(roomsStatusEl, await parseErrorMessage(response), true);
    return;
  }

  const body = await response.json();
  renderRoomDetail(body.room);
}

function renderRoomDetail(room) {
  detailSection.hidden = false;
  detailRoomIdentifierEl.textContent = room.room_identifier;
  detailBuildingEl.textContent = room.building;
  detailCapacityEl.textContent = String(room.capacity);
  detailAmenitiesEl.textContent = room.amenities.length ? room.amenities.join(", ") : "None";

  renderOccupancy(room.occupancy);
}

function renderOccupancy(occupancy) {
  clearExpirationTimer();
  detailOccupancyLabelEl.textContent = occupancy.label;

  if (occupancy.latest_report_time) {
    const reportedAt = new Date(occupancy.latest_report_time).toLocaleString();
    detailOccupancyTimingEl.textContent = `Last reported: ${reportedAt}`;
  } else {
    detailOccupancyTimingEl.textContent = "No report yet.";
  }

  if (occupancy.remaining_seconds > 0) {
    expirationTimerId = setTimeout(() => {
      detailOccupancyLabelEl.textContent = "Unknown";
    }, occupancy.remaining_seconds * 1000);
  }
}

async function refreshCurrentOccupancy() {
  if (!currentRoomIdentifier || detailSection.hidden) {
    return;
  }

  let response;
  try {
    response = await fetch(`/api/rooms/${encodeURIComponent(currentRoomIdentifier)}/occupancy`);
  } catch (err) {
    return;
  }

  if (!response.ok) {
    return;
  }

  const body = await response.json();
  renderOccupancy(body.occupancy);
}

function closeRoomDetail() {
  clearExpirationTimer();
  currentRoomIdentifier = null;
  detailSection.hidden = true;
  showStatus(reportStatusEl, "", false);
}

async function submitReport(observation) {
  if (!currentRoomIdentifier) {
    return;
  }

  reportEmptyButton.disabled = true;
  reportOccupiedButton.disabled = true;
  showStatus(reportStatusEl, "Submitting report…", false);

  let response;
  try {
    response = await fetch(`/api/rooms/${encodeURIComponent(currentRoomIdentifier)}/reports`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ observation }),
    });
  } catch (err) {
    showStatus(
      reportStatusEl,
      "Could not confirm whether the report was received. Reload the room status before trying again.",
      true
    );
    reportEmptyButton.disabled = false;
    reportOccupiedButton.disabled = false;
    return;
  }

  reportEmptyButton.disabled = false;
  reportOccupiedButton.disabled = false;

  if (!response.ok) {
    showStatus(reportStatusEl, await parseErrorMessage(response), true);
    return;
  }

  const body = await response.json();
  showStatus(reportStatusEl, "Report accepted.", false);
  renderOccupancy(body.occupancy);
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
    refreshCurrentOccupancy();
  }
});

loadRooms();
