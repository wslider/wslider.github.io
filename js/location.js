async function getLocation() {
  if (!navigator.geolocation) {
    return { lat: 38.50, lon: -85.00 };
  }

  return new Promise((resolve) => {
    navigator.geolocation.getCurrentPosition(
      (position) => {
        resolve({
          lat: position.coords.latitude,
          lon: position.coords.longitude
        });
      },
      () => resolve({ lat: 38.50, lon: -85.00 }),
      { timeout: 10000, maximumAge: 300000 } // cache for 5 min
    );
  });
}

async function fillLocation() {
  const coords = await getLocation();
  const latInput = document.querySelector('input[name="lat"]');
  const lonInput = document.querySelector('input[name="lon"]');

  if (latInput) latInput.value = Math.round(coords.lat * 100) / 100;
  if (lonInput) lonInput.value = Math.round(coords.lon * 100) / 100;
}

// Run once the DOM is ready
document.addEventListener("DOMContentLoaded", fillLocation);

// Optional: also refresh if the user clicks a "Get location" button later