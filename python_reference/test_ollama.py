"""
Quick Test Script for Ollama Integration

Run this script to verify your Ollama setup is working correctly.
"""

import sys
from ollama_service import OllamaService, OllamaConfig

def test_ollama_connection():
    """Test 1: Verify Ollama is running and accessible"""
    print("=" * 70)
    print("TEST 1: Checking Ollama Connection")
    print("=" * 70)
    
    try:
        service = OllamaService()
        print("✓ SUCCESS: Ollama is running and accessible!\n")
        return True
    except ConnectionError as e:
        print(f"✗ FAILED: {e}\n")
        print("To fix:")
        print("  1. Make sure Ollama is installed: https://ollama.ai")
        print("  2. Start Ollama: ollama serve")
        print("  3. Run this test again\n")
        return False

def test_topic_extraction():
    """Test 2: Test topic extraction with sample text"""
    print("=" * 70)
    print("TEST 2: Topic Extraction")
    print("=" * 70)
    
    sample_text = """
    Introduction to Photosynthesis
    
    Photosynthesis is the process by which green plants and some other organisms 
    use sunlight to synthesize foods with the help of chlorophyll. This process 
    converts carbon dioxide and water into glucose and oxygen.
    
    The Light-Dependent Reactions
    
    These reactions occur in the thylakoid membranes of chloroplasts. Light energy 
    is absorbed by chlorophyll and converted into chemical energy in the form of 
    ATP and NADPH.
    
    The Calvin Cycle
    
    Also known as light-independent reactions, the Calvin cycle uses ATP and NADPH 
    from the light-dependent reactions to convert carbon dioxide into glucose.
    """
    
    try:
        service = OllamaService()
        print("Extracting topics from sample biology text...")
        print("(This may take 30-60 seconds depending on your hardware)\n")
        
        topics = service.extract_topics_from_text(sample_text)
        
        if topics:
            print(f"\n✓ SUCCESS: Extracted {len(topics)} topics:\n")
            for i, topic in enumerate(topics, 1):
                print(f"{i}. {topic['title']}")
                print(f"   {topic['description']}\n")
            return True
        else:
            print("✗ FAILED: No topics extracted\n")
            return False
            
    except Exception as e:
        print(f"✗ FAILED: {e}\n")
        return False

def test_quiz_generation():
    """Test 3: Test quiz generation with sample text"""
    print("=" * 70)
    print("TEST 3: Quiz Generation")
    print("=" * 70)
    
    sample_text = """
    The Water Cycle
    
    The water cycle, also known as the hydrologic cycle, describes the continuous 
    movement of water on, above, and below the surface of the Earth. The main 
    processes include evaporation, condensation, precipitation, and collection.
    
    Evaporation occurs when the sun heats up water in rivers, lakes, or the ocean 
    and turns it into vapor or steam. Condensation happens when water vapor in the 
    air cools down and changes back into liquid water, forming clouds.
    """
    
    try:
        service = OllamaService()
        print("Generating quiz questions from sample text...")
        print("(This may take 30-90 seconds depending on your hardware)\n")
        
        questions = service.generate_quiz_from_text(
            sample_text,
            ["The Water Cycle"],
            question_count=2
        )
        
        if questions:
            print(f"\n✓ SUCCESS: Generated {len(questions)} questions:\n")
            for i, q in enumerate(questions, 1):
                print(f"Question {i}: {q['question']}")
                for j, opt in enumerate(q['options']):
                    marker = "→" if j == q['correctAnswerIndex'] else " "
                    print(f"  {marker} {chr(65+j)}. {opt}")
                print(f"\nExplanation: {q['explanation']}\n")
                print("-" * 70 + "\n")
            return True
        else:
            print("✗ FAILED: No questions generated\n")
            return False
            
    except Exception as e:
        print(f"✗ FAILED: {e}\n")
        return False

def main():
    """Run all tests"""
    print("\n" + "=" * 70)
    print("OLLAMA INTEGRATION TEST SUITE")
    print("=" * 70 + "\n")
    
    results = []
    
    # Test 1: Connection
    results.append(("Connection Test", test_ollama_connection()))
    
    if not results[0][1]:
        print("\n⚠️  Skipping remaining tests - fix connection first\n")
        sys.exit(1)
    
    # Test 2: Topic Extraction
    results.append(("Topic Extraction", test_topic_extraction()))
    
    # Test 3: Quiz Generation
    results.append(("Quiz Generation", test_quiz_generation()))
    
    # Summary
    print("=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Your Ollama setup is working perfectly!")
        print("\nNext steps:")
        print("  1. Read OLLAMA_SETUP.md for detailed usage instructions")
        print("  2. Try with your own PDF documents")
        print("  3. Experiment with different models (ollama pull <model>)")
    else:
        print("\n⚠️  Some tests failed. Please check the errors above.")
    
    print("=" * 70 + "\n")

if __name__ == "__main__":
    main()
