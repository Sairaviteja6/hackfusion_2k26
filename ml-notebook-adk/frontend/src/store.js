import { create } from 'zustand';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8001';

const useStore = create((set, get) => ({
  // Pipeline state
  // 0=prompt, 1=processing, 2=results
  currentStep: 0,
  loading: false,
  error: null,

  // User input
  userPrompt: '',
  setUserPrompt: (p) => set({ userPrompt: p }),

  // Agent progress tracking
  agentProgress: [],
  currentAgent: '',

  // Results from the pipeline
  parsedIntent: null,
  datasets: [],
  selectedDataset: null,
  datasetProfile: null,
  generatedCells: [],
  notebookPath: '',
  zipPath: '',
  rawResponse: '',

  // Actions
  clearError: () => set({ error: null }),

  reset: () => set({
    currentStep: 0,
    loading: false,
    error: null,
    userPrompt: '',
    agentProgress: [],
    currentAgent: '',
    parsedIntent: null,
    datasets: [],
    selectedDataset: null,
    datasetProfile: null,
    generatedCells: [],
    notebookPath: '',
    zipPath: '',
    rawResponse: '',
  }),

  // Run the entire pipeline in ONE call (ADK orchestrated)
  runPipeline: async () => {
    const { userPrompt } = get();
    if (!userPrompt.trim()) return;

    set({
      loading: true,
      error: null,
      currentStep: 1,
      agentProgress: [
        { agent: 'Intent Parser', status: 'pending', icon: '🧠' },
        { agent: 'Dataset Finder', status: 'pending', icon: '📊' },
        { agent: 'EDA Generator', status: 'pending', icon: '📈' },
        { agent: 'Model Builder', status: 'pending', icon: '🤖' },
        { agent: 'Notebook Assembler', status: 'pending', icon: '📓' },
      ],
      currentAgent: 'Intent Parser',
    });

    // Simulate agent progress animation
    const agentNames = ['Intent Parser', 'Dataset Finder', 'EDA Generator', 'Model Builder', 'Notebook Assembler'];
    let progressIdx = 0;

    const progressInterval = setInterval(() => {
      progressIdx++;
      if (progressIdx >= agentNames.length) {
        clearInterval(progressInterval);
        return;
      }

      set((state) => ({
        currentAgent: agentNames[progressIdx],
        agentProgress: state.agentProgress.map((a, i) => ({
          ...a,
          status: i < progressIdx ? 'done' : i === progressIdx ? 'active' : 'pending',
        })),
      }));
    }, 8000); // Each agent ~8s estimate

    try {
      const res = await fetch(`${API_BASE}/run-pipeline`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ prompt: userPrompt }),
      });

      clearInterval(progressInterval);

      if (!res.ok) {
        const errData = await res.json().catch(() => ({ detail: 'Unknown error' }));
        throw new Error(errData.detail || `Server error: ${res.status}`);
      }

      const data = await res.json();

      // Mark all agents as done
      set((state) => ({
        agentProgress: state.agentProgress.map((a) => ({ ...a, status: 'done' })),
        currentAgent: 'Complete',
      }));

      // Small delay for visual effect
      await new Promise(r => setTimeout(r, 500));

      set({
        parsedIntent: data.intent || null,
        datasets: data.datasets || [],
        selectedDataset: data.selected_dataset || null,
        datasetProfile: data.dataset_profile || null,
        generatedCells: data.cells || [],
        notebookPath: data.notebook_path || '',
        zipPath: data.zip_path || '',
        rawResponse: data.raw_response || '',
        currentStep: 2,
        loading: false,
      });
    } catch (e) {
      clearInterval(progressInterval);
      set({
        error: e.message,
        loading: false,
        agentProgress: get().agentProgress.map((a) =>
          a.status === 'active' ? { ...a, status: 'error' } : a
        ),
      });
    }
  },

  // Demo: auto-fill and run
  runDemo: async () => {
    set({
      userPrompt: 'Build a machine learning model to predict Titanic passenger survival using classification. Use features like age, sex, class, and fare to predict if a passenger survived.',
    });
    await new Promise(r => setTimeout(r, 200));
    await get().runPipeline();
  },
}));

export default useStore;
