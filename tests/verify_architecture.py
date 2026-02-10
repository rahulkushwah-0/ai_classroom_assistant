import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parents[1]))

from classroomassist.config.settings import get_settings
from classroomassist.infrastructure.llm.providers import create_llm_provider, OllamaProvider
from classroomassist.infrastructure.prompts.manager import FilePromptManager
from classroomassist.infrastructure.safety.semantic_guard import SemanticSafetyGuard
from classroomassist.application.classroom_service import ClassroomService

def mock_listen():
    return "exit"

def mock_speak(text: str):
    print(f"Robot: {text}")

def test_wiring():
    print("Testing Architecture Wiring...")
    
    # 1. Config
    try:
        settings = get_settings()
        print(f"✅ Settings loaded. Base dir: {settings.base_dir}")
    except Exception as e:
        print(f"❌ Settings failed: {e}")
        return

    # 2. LLM Provider
    try:
        llm = create_llm_provider(settings)
        print(f"✅ LLM Provider created: {type(llm).__name__}")
    except Exception as e:
        print(f"❌ LLM Provider creation failed: {e}")
        return

    # 3. Prompt Manager
    try:
        pm = FilePromptManager()
        text = pm.get_prompt("ai_teacher", context="test", question="test")
        print(f"✅ Prompt Manager loaded and rendered template.")
    except Exception as e:
        print(f"❌ Prompt Manager failed: {e}")
        return

    # 4. Safety Guard
    try:
        # Takes a bit to import embeddings, so we just instantiate
        sg = SemanticSafetyGuard()
        print(f"✅ Safety Guard instantiated.")
    except Exception as e:
        print(f"❌ Safety Guard failed: {e}")
        return

    # 5. Service Assembly
    try:
        service = ClassroomService(
            settings=settings,
            listen=mock_listen,
            speak=mock_speak,
            llm_provider=llm,
            prompt_manager=pm,
            safety_guard=sg,
        )
        print(f"✅ ClassroomService assembled successfully.")
    except Exception as e:
        print(f"❌ Service assembly failed: {e}")
        return

    print("\nArchitecture verification successful!")

if __name__ == "__main__":
    test_wiring()
