<div align="center">

![Awesome GenAI](./assets/banner.webp)

# Awesome GenAI [![Awesome](https://awesome.re/badge.svg)](https://awesome.re)

[![License: CC0-1.0](https://img.shields.io/badge/License-CC0_1.0-lightgrey.svg)](LICENSE)
[![Link Check](https://github.com/cc4i/awesome-genai/actions/workflows/check-links.yml/badge.svg)](https://github.com/cc4i/awesome-genai/actions/workflows/check-links.yml)

**A curated list of high-signal Generative AI demos, models, agent frameworks, protocols, tools, and engineering resources.**

</div>

## Contents

- [Featured Projects](#-featured-projects)
- [Foundation Models & APIs](#-foundation-models--apis)
- [Agent Frameworks & Orchestration](#-agent-frameworks--orchestration)
- [Protocols, Tools & Interoperability](#-protocols-tools--interoperability)
- [Multimodal, Live Audio & Video](#-multimodal-live-audio--video)
- [Coding Agents & AI IDEs](#-coding-agents--ai-ides)
- [RAG, Memory & Document Parsing](#-rag-memory--document-parsing)
- [Evaluation, Observability & Guardrails](#-evaluation-observability--guardrails)
- [Serving, Inference & Infrastructure](#-serving-inference--infrastructure)
- [Cookbooks, Benchmarks & Papers](#-cookbooks-benchmarks--papers)
- [AI Lab (Original Experiments)](#-ai-lab-original-experiments)

---

## ⭐ Featured Projects

Flagship public and private projects built by [cc4i](https://github.com/cc4i). Private repositories include a one-click link to request access.

- [mustang-67-fastback](https://github.com/cc4i/mustang-67-fastback) - 100% procedural Python/Blender 1:20 printable RC 1967 Mustang Fastback with an [interactive 3D studio](https://cc4i.github.io/mustang-67-fastback/) and optional Gemini Robotics ER autonomous upgrade.
- [kais](https://github.com/cc4i/kais) - Model-agnostic Kubernetes terminal UI (Bubble Tea v2) and headless SRE diagnostic CLI with four zero-token cockpits and policy-gated AI triage.
- [coda](https://github.com/cc4i/coda) *(Private · [Request Access](https://github.com/cc4i/awesome-genai/issues/new?template=request-access.yml&title=Access+Request%3A+coda&repo=coda))* - GenAI communication coaching platform with Gemini Live voice simulations, multi-persona rooms, screen sharing, and analytics.
- [codahive](https://github.com/cc4i/codahive) *(Private · [Request Access](https://github.com/cc4i/awesome-genai/issues/new?template=request-access.yml&title=Access+Request%3A+codahive&repo=codahive))* - Digital People, multi-agent Roundtable, and Vanguard playbook orchestration platform supporting voice and text collaboration.

## 🧠 Foundation Models & APIs

- [Google Gemini API](https://ai.google.dev/) - Developer platform and SDKs for Google's Gemini multimodal models, Live API, and media generation.
- [Vertex AI Generative AI](https://cloud.google.com/vertex-ai/generative-ai/docs) - Enterprise Google Cloud platform for serving Gemini, Imagen, Veo, Claude, and open-weight models with governance.
- [Anthropic Claude](https://docs.anthropic.com/) - Frontier reasoning and coding model family with tool use, extended thinking, and prompt caching.
- [OpenAI Platform](https://platform.openai.com/docs) - API platform for GPT reasoning models, Realtime audio, Responses API, and structured outputs.
- [Amazon Bedrock](https://aws.amazon.com/bedrock/) - Managed AWS service offering unified API access to foundation models from Anthropic, Meta, Mistral, and Amazon Nova.
- [Google Gemma](https://ai.google.dev/gemma) - Open-weight lightweight model family built from the same research and technology as Gemini.
- [DeepSeek](https://github.com/deepseek-ai) - Open-weight reasoning and mixture-of-experts language models including DeepSeek-R1 and DeepSeek-V3.
- [Qwen](https://github.com/QwenLM/Qwen) - Open-weight multilingual, coding, vision-language, and audio model suite from Alibaba Cloud.
- [Meta Llama](https://www.llama.com/) - Widely adopted open-weight foundation model family supporting text and multimodal workloads.

## 🤖 Agent Frameworks & Orchestration

- [Google Agent Development Kit (ADK)](https://github.com/google/adk-python) - Code-first Python toolkit for building, evaluating, and deploying multi-agent systems and workflows.
- [Agent Starter Pack](https://github.com/GoogleCloudPlatform/agent-starter-pack) - Production-ready templates for ADK, LangGraph, and Live agents with Terraform, CI/CD, and observability.
- [LangGraph](https://github.com/langchain-ai/langgraph) - Stateful, graph-based orchestration framework for cyclical, human-in-the-loop, and durable agent workflows.
- [PydanticAI](https://github.com/pydantic/pydantic-ai) - Type-safe Python agent framework with structured outputs, dependency injection, and model-agnostic providers.
- [OpenAI Agents SDK](https://github.com/openai/openai-agents-python) - Lightweight Python framework for multi-agent handoffs, guardrails, and tracing.
- [Strands Agents](https://github.com/strands-agents/sdk-python) - Model-driven open-source agent SDK from AWS supporting MCP tools and Bedrock or local models.
- [LlamaIndex](https://github.com/run-llama/llama_index) - Data framework and event-driven workflow engine for context-augmented LLM applications.
- [Microsoft AutoGen](https://github.com/microsoft/autogen) - Asynchronous multi-agent conversation and orchestration framework for distributed workflows.
- [CrewAI](https://github.com/crewAIInc/crewAI) - Role-based multi-agent orchestration framework for collaborative task automation.

## 🔌 Protocols, Tools & Interoperability

- [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) - Open standard for connecting AI applications to external data sources, tools, and prompts.
- [Agent2Agent (A2A) Protocol](https://github.com/a2aproject/A2A) - Open protocol enabling interoperable discovery, task handoff, and collaboration across independent AI agents.
- [MCP Toolbox for Databases](https://github.com/googleapis/genai-toolbox) - Open-source MCP server for secure, connection-pooled database tool access across Postgres, AlloyDB, and BigQuery.
- [Browser Use](https://github.com/browser-use/browser-use) - AI browser automation library enabling agents to navigate, extract, and interact with web applications.
- [E2B](https://github.com/e2b-dev/e2b) - Open-source cloud sandbox runtime for executing untrusted AI-generated code safely.
- [Firecrawl](https://github.com/mendableai/firecrawl) - Web crawling and structured markdown extraction API built for LLM and RAG pipelines.

## 🎬 Multimodal, Live Audio & Video

- [GenAI Processors](https://github.com/google-gemini/genai-processors) - Lightweight Python library for composing asynchronous streaming multimodal and Gemini Live API pipelines.
- [LiveKit Agents](https://github.com/livekit/agents) - Real-time WebRTC framework for building low-latency voice, video, and multimodal AI agents.
- [Pipecat](https://github.com/pipecat-ai/pipecat) - Open-source Python framework for real-time voice and multimodal conversational pipelines.
- [Google Veo](https://deepmind.google/models/veo/) - High-definition text-to-video and image-to-video generative model with synchronized audio support.
- [Google Imagen](https://deepmind.google/models/imagen/) - High-fidelity text-to-image generation and editing model family.
- [Black Forest Labs FLUX](https://github.com/black-forest-labs/flux) - Open-weight rectified-flow image generation model suite.
- [ComfyUI](https://github.com/comfyanonymous/ComfyUI) - Node-based visual workflow engine for diffusion, video, and local multimodal pipelines.

## 💻 Coding Agents & AI IDEs

- [Gemini CLI](https://github.com/google-gemini/gemini-cli) - Open-source terminal coding agent powered by Gemini with MCP and shell tool integration.
- [Claude Code](https://docs.anthropic.com/en/docs/claude-code/overview) - Agentic terminal coding tool for codebase understanding, editing, and git workflows.
- [OpenHands](https://github.com/All-Hands-AI/OpenHands) - Open-source platform for autonomous software engineering agents running in sandboxed environments.
- [Aider](https://github.com/Aider-AI/aider) - Terminal pair-programming assistant with repository mapping and automatic git commits.
- [Cline](https://github.com/cline/cline) - Autonomous VS Code coding agent supporting human-in-the-loop approvals, browser control, and MCP.
- [SWE-agent](https://github.com/SWE-agent/SWE-agent) - Research and engineering agent that turns LMs into autonomous GitHub issue resolvers.

## 📚 RAG, Memory & Document Parsing

- [Docling](https://github.com/docling-project/docling) - High-accuracy document parser converting PDFs, Office files, and images into structured Markdown and JSON.
- [Unstructured](https://github.com/Unstructured-IO/unstructured) - Open-source ingestion and preprocessing pipeline for extracting clean text from diverse file formats.
- [Qdrant](https://github.com/qdrant/qdrant) - High-performance Rust vector database with hybrid search, filtering, and quantization.
- [pgvector](https://github.com/pgvector/pgvector) - Open-source vector similarity search extension for PostgreSQL and AlloyDB.
- [Microsoft GraphRAG](https://github.com/microsoft/graphrag) - Modular graph-based Retrieval-Augmented Generation system for global sensemaking over private corpora.
- [Mem0](https://github.com/mem0ai/mem0) - Persistent, user- and session-scoped memory layer for personalized AI agents.
- [Letta](https://github.com/letta-ai/letta) - Stateful agent platform with self-editing tiered memory inspired by MemGPT.

## 🛡️ Evaluation, Observability & Guardrails

- [Promptfoo](https://github.com/promptfoo/promptfoo) - CLI and CI-friendly framework for LLM prompt evaluation, model comparison, and red-teaming.
- [Langfuse](https://github.com/langfuse/langfuse) - Open-source LLM observability, tracing, prompt management, and evaluation platform.
- [Arize Phoenix](https://github.com/Arize-ai/phoenix) - OpenTelemetry-native AI tracing, dataset evaluation, and retrieval diagnostics tool.
- [DeepEval](https://github.com/confident-ai/deepeval) - Pytest-like evaluation framework with faithfulness, hallucination, and RAG metrics.
- [OpenTelemetry GenAI Semantic Conventions](https://opentelemetry.io/docs/specs/semconv/gen-ai/) - Standardized telemetry schema for LLM spans, token metrics, and agent tool calls.
- [NVIDIA NeMo Guardrails](https://github.com/NVIDIA/NeMo-Guardrails) - Programmable guardrail toolkit for topical, safety, and jailbreak controls in LLM apps.

## ⚡ Serving, Inference & Infrastructure

- [vLLM](https://github.com/vllm-project/vllm) - High-throughput, memory-efficient LLM serving engine built around PagedAttention.
- [SGLang](https://github.com/sgl-project/sglang) - Fast serving runtime with RadixAttention prefix caching and constrained structured decoding.
- [Ollama](https://github.com/ollama/ollama) - Local runtime for pulling, quantizing, and serving open-weight LLMs and vision models.
- [llama.cpp](https://github.com/ggml-org/llama.cpp) - Dependency-free C/C++ inference engine for running quantized models across CPU, Apple Silicon, and GPU.
- [LiteLLM](https://github.com/BerriAI/litellm) - Unified proxy and SDK translating OpenAI-format calls across 100+ LLM providers with budgets and fallbacks.
- [GKE Inference Gateway](https://gateway-api-inference-extension.sigs.k8s.io/) - Kubernetes Gateway API extension for LLM-aware routing, prefix-cache locality, and LoRA scheduling.

## 📖 Cookbooks, Benchmarks & Papers

- [Gemini API Cookbook](https://github.com/google-gemini/cookbook) - Official examples and notebooks covering Gemini Live API, structured outputs, grounding, and Veo/Imagen.
- [Vertex AI Generative AI Samples](https://github.com/GoogleCloudPlatform/generative-ai) - Enterprise notebooks and reference architectures for Gemini, ADK, and Vertex AI evaluation.
- [Anthropic Cookbook](https://github.com/anthropics/anthropic-cookbook) - Practical recipes for tool use, retrieval, citations, and agentic patterns with Claude.
- [SWE-bench](https://www.swebench.com/) - Benchmark evaluating coding agents on real-world GitHub issue resolution.
- [LMArena](https://lmarena.ai/) - Open crowdsourced platform for blind human pairwise evaluation of foundation models.
- [Attention Is All You Need](https://arxiv.org/abs/1706.03762) - Seminal paper introducing the Transformer architecture.
- [ReAct: Synergizing Reasoning and Acting](https://arxiv.org/abs/2210.03629) - Foundational agent paper interleaving chain-of-thought reasoning with external tool execution.

## 🧪 AI Lab (Original Experiments)

Independent experimental Generative AI prototypes and agent demos built by [cc4i](https://github.com/cc4i).

- [story-gen](https://github.com/cc4i/story-gen) - End-to-end AI video storytelling platform turning ideas into characters, storyboards, scenes, audio, and merged videos with Google ADK, Gemini, Imagen, and Veo.
- [deep-search-adk](https://github.com/cc4i/deep-search-adk) - Multi-agent Deep Research assistant built on Google Agent Development Kit (ADK) with a FastAPI backend and evaluation suite.
- [rrd-console-adk](https://github.com/cc4i/rrd-console-adk) - Real-time Reputation Defender multi-agent console built with Google ADK and AlloyDB for social sentiment analysis and metadata operations.
- [nexshift-agent](https://github.com/cc4i/nexshift-agent) *(Private · [Request Access](https://github.com/cc4i/awesome-genai/issues/new?template=request-access.yml&title=Access+Request%3A+nexshift-agent&repo=nexshift-agent))* - AI-powered hospital nurse rostering multi-agent system combining Google ADK with OR-Tools constraint optimization.

---

## Contributing

Contributions are welcome! Please read the [contribution guidelines](CONTRIBUTING.md) before opening a pull request.
