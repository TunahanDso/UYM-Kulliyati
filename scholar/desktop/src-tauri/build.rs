fn main() { println!("cargo:rerun-if-env-changed=SCHOLAR_SUPABASE_PUBLISHABLE_KEY"); tauri_build::build(); }
