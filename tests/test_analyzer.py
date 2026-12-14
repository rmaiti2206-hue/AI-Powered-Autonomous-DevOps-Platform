from app.services.ai_analyzer import heuristic_analysis

def test_detects_crashloop():
    result = heuristic_analysis("Pod status: CrashLoopBackOff")
    assert "crashes" in result["issue"].lower()
