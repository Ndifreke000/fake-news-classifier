import { createClient } from '@supabase/supabase-js';
import type { Database } from './types';

const url = import.meta.env.VITE_SUPABASE_URL;
const key = import.meta.env.VITE_SUPABASE_PUBLISHABLE_KEY;

// Sign in, history and the language model analysis need a Supabase project.
// Without one the style checker still works and those parts are hidden.
export const supabaseConfigured = Boolean(url && key);

export const supabase = createClient<Database>(url || 'http://localhost:54321', key || 'not-configured', {
  auth: {
    storage: localStorage,
    persistSession: true,
    autoRefreshToken: supabaseConfigured,
  }
});
