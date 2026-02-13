module.exports = {
  apps: [{
    name: 'ollama-api',
    script: 'python',
    args: 'main.py',
    cwd: 'c:\\zqn\\2026\\ollama_FastAPI',
    instances: 1,
    autorestart: true,
    watch: false,
    max_memory_restart: '1G',
    env: {
      NODE_ENV: 'production'
    },
    error_file: './logs/err.log',
    out_file: './logs/out.log',
    log_date_format: 'YYYY-MM-DD HH:mm:ss',
    merge_logs: true
  }]
}
