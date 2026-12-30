/**
 * Client for the Python prediction service in api/ml_service.
 */

const API_BASE_URL =
    import.meta.env.VITE_ML_API_URL ||
    (import.meta.env.DEV
        ? 'http://localhost:8000'
        : 'https://yosemite000-misinformation-detector.hf.space');

// The service applies the same limits (api/ml_service/config.py).
export const MIN_TEXT_LENGTH = 10;
export const MAX_TEXT_LENGTH = 50000;

export interface WordPush {
    word: string;
    weight: number;
}

export interface PredictionResult {
    prediction: 'fake' | 'real';
    confidence: number;
    raw_score: number;
    // The first version of the service does not send these.
    toward_fake?: WordPush[];
    toward_real?: WordPush[];
    known_words?: number;
}

export interface ModelInfo {
    name: string;
    accuracy: number;
    test_articles: number;
    fake_found: number;
    real_found: number;
    right_when_it_says_fake: number;
    right_when_it_says_real: number;
    accuracy_first_25_words?: number;
}

/** The first model, measured by api/ml_service/evaluate_original.py. */
export const ORIGINAL_MODEL: ModelInfo = {
    name: 'PyTorch network, 1000 words',
    accuracy: 0.6953,
    test_articles: 15718,
    fake_found: 0.9922,
    real_found: 0.3266,
    right_when_it_says_fake: 0.6466,
    right_when_it_says_real: 0.9712,
};

export class MisinformationAPIError extends Error {
    constructor(message: string, public status?: number) {
        super(message);
        this.name = 'MisinformationAPIError';
    }
}

/** Returns the reason a text cannot be checked, or null when it can. */
export function textProblem(text: string): string | null {
    const size = text.trim().length;
    if (size === 0) return 'Please enter some text.';
    if (size < MIN_TEXT_LENGTH) return `Text is too short. The minimum is ${MIN_TEXT_LENGTH} characters.`;
    if (text.length > MAX_TEXT_LENGTH) {
        return `Text is too long. The maximum is ${MAX_TEXT_LENGTH.toLocaleString('en')} characters.`;
    }
    return null;
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
    let response: Response;
    try {
        response = await fetch(`${API_BASE_URL}${path}`, init);
    } catch {
        throw new MisinformationAPIError('The prediction service did not answer. It may be starting up. Try again in a minute.');
    }
    if (!response.ok) {
        const body = await response.json().catch(() => ({}));
        throw new MisinformationAPIError(
            typeof body.detail === 'string' ? body.detail : 'The prediction service could not check this text.',
            response.status
        );
    }
    return response.json();
}

export const misinformationAPI = {
    async predict(text: string): Promise<PredictionResult> {
        const problem = textProblem(text);
        if (problem) throw new MisinformationAPIError(problem);
        return request('/predict', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text }),
        });
    },

    /** Results of the model that is answering. The first version of the service has no /model. */
    async modelInfo(): Promise<ModelInfo> {
        try {
            return await request<ModelInfo>('/model');
        } catch (error) {
            if (error instanceof MisinformationAPIError && error.status === 404) return ORIGINAL_MODEL;
            throw error;
        }
    },
};
