import { Component } from "react";


class ErrorBoundary extends Component {

  constructor(props) {

    super(props);

    this.state = {
      hasError: false,
    };

  }


  static getDerivedStateFromError() {

    return {
      hasError: true,
    };

  }


  componentDidCatch(error, errorInfo) {

    console.error(
      "ShopSense rendering error:",
      error,
      errorInfo
    );

  }


  render() {

    if (this.state.hasError) {

      return (

        <main className="min-h-screen bg-gray-50 flex items-center justify-center px-6">

          <div className="bg-white rounded-3xl border border-gray-200 p-10 text-center max-w-lg shadow-sm">

            <div className="text-6xl mb-6">
              ⚠️
            </div>

            <h1 className="text-3xl font-bold text-gray-900">

              Something went wrong

            </h1>

            <p className="text-gray-500 mt-4 leading-7">

              ShopSense encountered an unexpected problem.
              Please reload the page or return to the homepage.

            </p>

            <div className="flex flex-wrap justify-center gap-4 mt-8">

              <button
                type="button"
                onClick={() => window.location.reload()}
                className="bg-blue-600 text-white px-6 py-3 rounded-xl hover:bg-blue-700 cursor-pointer"
              >

                Reload Page

              </button>

              <a
                href="/"
                className="border border-gray-300 text-gray-700 px-6 py-3 rounded-xl hover:bg-gray-100"
              >

                Go Home

              </a>

            </div>

          </div>

        </main>

      );

    }

    return this.props.children;

  }

}

export default ErrorBoundary;