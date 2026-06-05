#!/usr/bin/env python3
"""GALACTICA MCP Server — Scientific language model as MCP tools."""

import argparse
import asyncio
import logging
import sys
from typing import Any

import torch
from transformers import AutoTokenizer, OPTForCausalLM
from mcp.server.fastmcp import FastMCP

logger = logging.getLogger("galactica-mcp")

MODEL_MAP = {
    "mini": "facebook/galactica-125m",
    "base": "facebook/galactica-1.3b",
    "standard": "facebook/galactica-6.7b",
    "large": "facebook/galactica-30b",
    "huge": "facebook/galactica-120b",
}


class GalacticaModel:
    """GALACTICA model wrapper using transformers."""

    def __init__(self, model_name: str = "standard"):
        self.model_name = model_name
        self.hf_model_id = MODEL_MAP[model_name]
        self._tokenizer = None
        self._model = None

    def load(self) -> None:
        if self._model is None:
            logger.info(f"Loading GALACTICA model: {self.hf_model_id} ...")
            self._tokenizer = AutoTokenizer.from_pretrained(self.hf_model_id)
            self._model = OPTForCausalLM.from_pretrained(
                self.hf_model_id,
                torch_dtype=torch.float16,
                low_cpu_mem_usage=True,
                device_map="cuda",
            )
            logger.info(f"GALACTICA model loaded: {self.hf_model_id}")

    def generate(self, text: str, max_new_tokens: int = 256,
                 top_p: float = 0.95, temperature: float = 0.7) -> str:
        self.load()
        input_ids = self._tokenizer(text, return_tensors="pt").input_ids.to(
            self._model.device
        )
        with torch.no_grad():
            outputs = self._model.generate(
                input_ids,
                max_new_tokens=max_new_tokens,
                top_p=top_p,
                temperature=temperature,
                do_sample=True,
            )
        return self._tokenizer.decode(outputs[0], skip_special_tokens=False)


# --- Global model instance (set in main) ---
model: GalacticaModel | None = None


def get_model() -> GalacticaModel:
    assert model is not None, "Model not initialized"
    return model


# --- MCP Server ---
mcp = FastMCP(
    "galactica-mcp",
    instructions="GALACTICA scientific language model — citation prediction, molecule generation, protein annotation, LaTeX, reasoning, and more",
)


@mcp.tool()
async def generate_text(
    prompt: str,
    max_new_tokens: int = 256,
    top_p: float = 0.95,
) -> str:
    """Generate free-form scientific text. Use for autocomplete, document writing, and general scientific generation.

    Args:
        prompt: The text prompt to continue generating from.
        max_new_tokens: Maximum number of new tokens to generate (default: 256).
        top_p: Nucleus sampling parameter (default: 0.95).
    """
    m = get_model()
    result = await asyncio.to_thread(
        m.generate, prompt, max_new_tokens=max_new_tokens, top_p=top_p
    )
    return result


@mcp.tool()
async def predict_citations(
    text: str,
    max_new_tokens: int = 256,
) -> str:
    """Predict relevant academic citations for a given text. Append [START_REF] to trigger citation prediction.

    Args:
        text: Scientific text that needs citations. The model will predict relevant references.
        max_new_tokens: Maximum number of new tokens to generate (default: 256).
    """
    m = get_model()
    if "[START_REF]" not in text:
        text = text.rstrip() + " [START_REF]"
    result = await asyncio.to_thread(
        m.generate, text, max_new_tokens=max_new_tokens
    )
    return result


@mcp.tool()
async def generate_latex(
    description: str,
    max_new_tokens: int = 256,
) -> str:
    r"""Generate LaTeX mathematical formulas from a natural language description.

    Args:
        description: Natural language description of the formula (e.g. "The Schwarzschild radius is defined as:").
        max_new_tokens: Maximum number of new tokens to generate (default: 256).
    """
    m = get_model()
    prompt = f"{description.rstrip()}\n\n\\["
    result = await asyncio.to_thread(
        m.generate, prompt, max_new_tokens=max_new_tokens
    )
    return result


@mcp.tool()
async def generate_molecule(
    description: str = "",
    max_new_tokens: int = 300,
) -> str:
    """Generate a molecule in SMILES notation with computed properties. Optionally provide a description of desired properties.

    Args:
        description: Optional description of desired molecule properties (e.g. "with 4 hydrogen bond donors"). Leave empty for random generation.
        max_new_tokens: Maximum number of new tokens to generate (default: 300).
    """
    m = get_model()
    if description:
        prompt = f"{description}\n\n[START_I_SMILES]"
    else:
        prompt = "[START_I_SMILES]"
    result = await asyncio.to_thread(
        m.generate, prompt, max_new_tokens=max_new_tokens
    )
    return result


@mcp.tool()
async def predict_protein_annotations(
    amino_sequence: str,
    annotation_type: str = "Keywords",
    max_new_tokens: int = 300,
) -> str:
    """Predict annotations for a protein given its amino acid sequence.

    Args:
        amino_sequence: Protein amino acid sequence (e.g. "GHMQSITAGQKVIS...").
        annotation_type: Type of annotation to predict — "Keywords", "Function", "Subcellular location", or "References" (default: "Keywords").
        max_new_tokens: Maximum number of new tokens to generate (default: 300).
    """
    m = get_model()
    prompt = f"[START_AMINO]{amino_sequence}[END_AMINO] ## {annotation_type}"
    result = await asyncio.to_thread(
        m.generate, prompt, max_new_tokens=max_new_tokens
    )
    return result


@mcp.tool()
async def scientific_qa(
    question: str,
    max_new_tokens: int = 512,
) -> str:
    """Answer a scientific question using GALACTICA's scientific knowledge.

    Args:
        question: A scientific question in natural language (e.g. "What is the notch signaling pathway?").
        max_new_tokens: Maximum number of new tokens to generate (default: 512).
    """
    m = get_model()
    prompt = f"Question: {question}\n\nAnswer:"
    result = await asyncio.to_thread(
        m.generate, prompt, max_new_tokens=max_new_tokens
    )
    return result


@mcp.tool()
async def reasoning(
    problem: str,
    max_new_tokens: int = 512,
) -> str:
    """Solve a scientific/mathematical problem with step-by-step reasoning using GALACTICA's <work> token.

    Args:
        problem: A problem statement that requires step-by-step reasoning (e.g. "A force of 0.6N is applied to an object, which accelerates at 3m/s. What is its mass?").
        max_new_tokens: Maximum number of new tokens to generate (default: 512).
    """
    m = get_model()
    prompt = f"{problem} <work>"
    result = await asyncio.to_thread(
        m.generate, prompt, max_new_tokens=max_new_tokens
    )
    return result


@mcp.tool()
async def summarize(
    text: str,
    max_new_tokens: int = 256,
) -> str:
    """Generate a TLDR summary of scientific text.

    Args:
        text: The scientific text to summarize.
        max_new_tokens: Maximum number of new tokens to generate (default: 256).
    """
    m = get_model()
    prompt = f"{text}\n\nTLDR:"
    result = await asyncio.to_thread(
        m.generate, prompt, max_new_tokens=max_new_tokens
    )
    return result


@mcp.tool()
async def model_info() -> str:
    """Get information about the loaded GALACTICA model.

    Returns model name, size, and available capabilities.
    """
    m = get_model()
    model_sizes = {
        "mini": "125M parameters",
        "base": "1.3B parameters",
        "standard": "6.7B parameters",
        "large": "30B parameters",
        "huge": "120B parameters",
    }
    size = model_sizes.get(m.model_name, "unknown")
    capabilities = [
        "generate_text — Free-form scientific text generation",
        "predict_citations — Academic citation prediction",
        "generate_latex — LaTeX formula generation",
        "generate_molecule — SMILES molecule generation with properties",
        "predict_protein_annotations — Protein annotation prediction",
        "scientific_qa — Scientific question answering",
        "reasoning — Step-by-step mathematical/scientific reasoning",
        "summarize — TLDR summarization",
    ]
    return (
        f"Model: GALACTICA ({m.model_name})\n"
        f"Size: {size}\n"
        f"Source: facebook/galactica-6.7b (Meta AI)\n"
        f"Paper: Galactica: A Large Language Model for Science (2022)\n\n"
        f"Capabilities ({len(capabilities)} tools):\n"
        + "\n".join(f"  • {c}" for c in capabilities)
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="GALACTICA MCP Server")
    parser.add_argument(
        "--model", default="standard",
        choices=["mini", "base", "standard", "large", "huge"],
        help="GALACTICA model size (default: standard = 6.7B)",
    )
    parser.add_argument(
        "--transport", default="http", choices=["stdio", "sse", "http"],
        help="MCP transport mode (default: http = Streamable HTTP)",
    )
    parser.add_argument(
        "--host", default="0.0.0.0",
        help="Host to bind (default: 0.0.0.0)",
    )
    parser.add_argument(
        "--port", type=int, default=3002,
        help="Port to listen on (default: 3002)",
    )
    parser.add_argument(
        "--preload", action="store_true",
        help="Preload model at startup instead of lazy loading",
    )
    return parser.parse_args()


def main() -> None:
    global model

    args = parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
        stream=sys.stderr,
    )

    model = GalacticaModel(args.model)

    if args.preload:
        model.load()

    logger.info(
        f"GALACTICA MCP Server starting — model={args.model}, "
        f"transport={args.transport}, host={args.host}, port={args.port}"
    )

    if args.transport == "stdio":
        mcp.run(transport="stdio")
    elif args.transport == "sse":
        import uvicorn

        mcp.settings.host = args.host
        mcp.settings.port = args.port

        from mcp.server.transport_security import TransportSecuritySettings
        mcp.settings.transport_security = TransportSecuritySettings(
            enable_dns_rebinding_protection=False,
        )

        starlette_app = mcp.sse_app()

        config = uvicorn.Config(
            starlette_app,
            host=args.host,
            port=args.port,
            log_level="info",
        )

        async def _serve_sse() -> None:
            server = uvicorn.Server(config)
            await server.serve()

        import anyio
        anyio.run(_serve_sse)
    else:
        # Streamable HTTP transport (default)
        import uvicorn

        mcp.settings.host = args.host
        mcp.settings.port = args.port

        from mcp.server.transport_security import TransportSecuritySettings
        mcp.settings.transport_security = TransportSecuritySettings(
            enable_dns_rebinding_protection=False,
        )

        starlette_app = mcp.streamable_http_app()

        config = uvicorn.Config(
            starlette_app,
            host=args.host,
            port=args.port,
            log_level="info",
        )

        async def _serve_http() -> None:
            server = uvicorn.Server(config)
            await server.serve()

        import anyio
        anyio.run(_serve_http)


if __name__ == "__main__":
    main()
