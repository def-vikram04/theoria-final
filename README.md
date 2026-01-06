# Advanced Bias Detection System

A comprehensive AI-powered system for detecting and analyzing bias in text content across multiple categories including gender, racial, age, religious, socioeconomic, disability, sexual orientation, political, and cultural bias.

## 🚀 Features

- **Multi-layered Detection**: Combines rule-based pattern matching with AI-powered analysis
- **Comprehensive Bias Categories**: Detects 9+ types of bias with detailed subcategories
- **Real-time Analysis**: Fast processing with confidence scoring and severity assessment
- **Detailed Explanations**: Educational feedback with improvement suggestions
- **Batch Processing**: Analyze multiple texts simultaneously
- **REST API**: Easy integration with existing applications
- **Extensible Architecture**: Modular design for easy customization

## 🏗️ Architecture

### Backend Structure
```
backend/
├── app/
│   ├── api/           # API endpoints
│   ├── core/          # Core bias detection logic
│   ├── models/        # Data models and schemas
│   ├── services/      # Business logic services
│   ├── utils/         # Utility functions
│   └── config/        # Configuration management
├── data/              # Training data and examples
├── tests/             # Test suites
└── requirements.txt   # Python dependencies
```

### Frontend Structure
```
frontend/
├── src/
│   ├── components/    # React components
│   ├── assets/        # Static assets
│   └── api.js         # API integration
├── public/            # Public assets
└── package.json       # Node.js dependencies
```

## 🛠️ Installation

### Prerequisites
- Python 3.11+
- Node.js 18+
- Docker (optional)

### Backend Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd bias-detection-system
   ```

2. **Set up Python environment**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

4. **Run the backend**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

### Frontend Setup

1. **Install dependencies**
   ```bash
   cd frontend
   npm install
   ```

2. **Configure environment**
   ```bash
   cp .env.development .env.local
   # Edit .env.local with your API URL
   ```

3. **Run the frontend**
   ```bash
   npm run dev
   ```

### Docker Setup

1. **Build and run with Docker Compose**
   ```bash
   docker-compose up --build
   ```

## 📖 API Documentation

### Main Endpoints

#### Analyze Text
```http
POST /api/v1/analyze
Content-Type: application/json

{
  "text": "Text to analyze for bias",
  "analysis_type": "comprehensive",
  "sensitivity_level": "medium"
}
```

#### Batch Analysis
```http
POST /api/v1/analyze/batch
Content-Type: application/json

{
  "texts": ["Text 1", "Text 2", "Text 3"],
  "analysis_type": "comprehensive"
}
```

#### Compare Texts
```http
POST /api/v1/analyze/compare
Content-Type: application/json

{
  "original_text": "Original text",
  "revised_text": "Revised text"
}
```

### Response Format
```json
{
  "analysis_id": "uuid",
  "bias_detected": true,
  "overall_confidence": 0.85,
  "severity_level": "medium",
  "bias_types": ["gender", "age"],
  "explanation": "Detailed explanation...",
  "suggestions": ["Suggestion 1", "Suggestion 2"],
  "processing_time": 0.45
}
```

## 🧪 Testing

### Run Backend Tests
```bash
cd backend
pytest tests/ -v --cov=app
```

### Run Frontend Tests
```bash
cd frontend
npm test
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `ENVIRONMENT` | Deployment environment | `development` |
| `DEBUG` | Enable debug mode | `false` |
| `OPENAI_API_KEY` | OpenAI API key | `None` |
| `ANTHROPIC_API_KEY` | Anthropic API key | `None` |
| `BIAS_CONFIDENCE_THRESHOLD` | Minimum confidence for bias detection | `0.5` |
| `MAX_TEXT_LENGTH` | Maximum text length for analysis | `10000` |

### Bias Detection Settings

The system supports configurable sensitivity levels:
- **Low**: Only detects obvious bias (threshold: 0.7)
- **Medium**: Balanced detection (threshold: 0.5)
- **High**: Sensitive detection (threshold: 0.3)
- **Maximum**: Detects subtle bias (threshold: 0.1)

## 🚀 Deployment

### Production Deployment

1. **Set environment variables**
   ```bash
   export ENVIRONMENT=production
   export DEBUG=false
   export SECRET_KEY=your-production-secret-key
   ```

2. **Deploy with Docker**
   ```bash
   docker-compose -f docker-compose.prod.yml up -d
   ```

### Cloud Deployment

The system supports deployment on:
- **Railway**: Use `railway.json` configuration
- **Vercel**: Frontend deployment with `vercel.json`
- **Heroku**: Backend deployment with `Procfile`
- **AWS/GCP/Azure**: Container deployment

## 📊 Monitoring

### Health Checks
- **Backend**: `GET /health`
- **Frontend**: Built-in health monitoring

### Metrics
- Request/response times
- Bias detection accuracy
- API usage statistics
- Error rates and logging

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines
- Follow PEP 8 for Python code
- Use ESLint/Prettier for JavaScript code
- Write tests for new features
- Update documentation

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- OpenAI and Anthropic for LLM APIs
- FastAPI and React communities
- Bias research and social justice organizations
- Contributors and testers

## 📞 Support

- **Documentation**: [Wiki](../../wiki)
- **Issues**: [GitHub Issues](../../issues)
- **Discussions**: [GitHub Discussions](../../discussions)
- **Email**: support@biasdetection.com

---

**Note**: This system is designed to assist in identifying potential bias, not to make definitive judgments. Human review and context consideration are always recommended for important decisions.