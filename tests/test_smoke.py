from app import create_app

def test_can_build_testing_app():
    app = create_app("testing")
    with app.test_client() as client:
        # we'll add real requests next
        print("Testing app + client created")