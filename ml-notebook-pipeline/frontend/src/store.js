import { create } from 'zustand';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const useStore = create((set, get) => ({
  // Current step: 0=prompt, 1=intent, 2=datasets, 3=preview, 4=code
  currentStep: 0,
  loading: false,
  error: null,

  // Step 0: User prompt
  userPrompt: '',
  setUserPrompt: (p) => set({ userPrompt: p }),

  // Step 1: Parsed intent
  parsedIntent: null,

  // Step 2: Datasets
  datasets: [],

  // Step 3: Selected dataset + profile
  selectedDataset: null,
  datasetProfile: null,

  // Step 4: Generated code
  generatedCells: [],
  notebookPath: '',
  zipPath: '',

  // Actions
  clearError: () => set({ error: null }),

  reset: () => set({
    currentStep: 0,
    loading: false,
    error: null,
    userPrompt: '',
    parsedIntent: null,
    datasets: [],
    selectedDataset: null,
    datasetProfile: null,
    generatedCells: [],
    notebookPath: '',
    zipPath: '',
  }),

  // Step 0 -> 1: Parse intent
  parseIntent: async () => {
    const { userPrompt } = get();
    if (!userPrompt.trim()) return;
    set({ loading: true, error: null });
    try {
      const res = await fetch(`${API_BASE}/parse-intent`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ prompt: userPrompt }),
      });
      if (!res.ok) throw new Error((await res.json()).detail || 'Failed to parse intent');
      const data = await res.json();
      set({ parsedIntent: data, currentStep: 1, loading: false });
    } catch (e) {
      set({ error: e.message, loading: false });
    }
  },

  // Step 1 -> 2: Search datasets
  searchDatasets: async () => {
    const { parsedIntent } = get();
    if (!parsedIntent) return;
    set({ loading: true, error: null });
    try {
      const res = await fetch(`${API_BASE}/search-datasets`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ parsed_intent: parsedIntent }),
      });
      if (!res.ok) throw new Error((await res.json()).detail || 'Failed to search datasets');
      const data = await res.json();
      set({ datasets: data.datasets || [], currentStep: 2, loading: false });
    } catch (e) {
      set({ error: e.message, loading: false });
    }
  },

  // Step 2 -> 3: Download + profile dataset
  selectAndDownloadDataset: async (dataset) => {
    set({ selectedDataset: dataset, loading: true, error: null });
    try {
      const res = await fetch(`${API_BASE}/download-dataset`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ dataset_ref: dataset.ref }),
      });
      if (!res.ok) throw new Error((await res.json()).detail || 'Failed to download dataset');
      const data = await res.json();
      set({ datasetProfile: data.profile, currentStep: 3, loading: false });
    } catch (e) {
      set({ error: e.message, loading: false });
    }
  },

  // Step 3 -> 4: Generate code
  generateCode: async () => {
    const { parsedIntent, datasetProfile, selectedDataset } = get();
    if (!parsedIntent || !datasetProfile || !selectedDataset) return;
    set({ loading: true, error: null });
    try {
      const res = await fetch(`${API_BASE}/generate-code`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          parsed_intent: parsedIntent,
          dataset_profile: datasetProfile,
          dataset_ref: selectedDataset.ref,
        }),
      });
      if (!res.ok) throw new Error((await res.json()).detail || 'Failed to generate code');
      const data = await res.json();
      set({
        generatedCells: data.cells || [],
        notebookPath: data.notebook_path || '',
        zipPath: data.zip_path || '',
        currentStep: 4,
        loading: false,
      });
    } catch (e) {
      set({ error: e.message, loading: false });
    }
  },

  // Demo: auto-fill Titanic prompt and run full flow
  runDemo: async () => {
    set({ userPrompt: 'Build a machine learning model to predict Titanic passenger survival using classification. Use features like age, sex, class, and fare to predict if a passenger survived.' });
    // Small delay so UI updates
    await new Promise(r => setTimeout(r, 200));
    await get().parseIntent();
    await new Promise(r => setTimeout(r, 200));
    await get().searchDatasets();
  },

  goToStep: (step) => set({ currentStep: step }),
}));

export default useStore;
