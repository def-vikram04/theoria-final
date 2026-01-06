const API = import.meta.env.VITE_API_URL || "http://localhost:8000";

export async function detectBias(text) {
  console.log('detectBias called with:', text);
  try {
    const res = await fetch(`${API}/analyze`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text }),
    });
    console.log('Response status:', res.status);
    if (!res.ok) {
      throw new Error(`API error: ${res.status} ${res.statusText}`);
    }
    const data = await res.json();
    console.log('detectBias response:', data);
    return data;
  } catch (err) {
    console.error('detectBias error:', err);
    throw err;
  }
}

export async function getHistory() {
  try {
    const res = await fetch(`${API}/history`);
    return res.json();
  } catch (err) {
    console.error('getHistory error:', err);
    throw err;
  }
}

export async function getResults() {
  try {
    console.log('Fetching results from:', `${API}/results`);
    const res = await fetch(`${API}/results`);
    console.log('Results response status:', res.status);
    const data = await res.json();
    console.log('Results data:', data);
    return data;
  } catch (err) {
    console.error('getResults error:', err);
    throw err;
  }
}
