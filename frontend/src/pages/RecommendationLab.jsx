import {
  useEffect,
  useState,
} from "react";

import {
  Brain,
  Users,
  Package,
  Activity,
  Database,
  Layers,
  Sparkles,
  Clock,
  RefreshCw,
  History,
  BarChart3,
} from "lucide-react";

import {
  getLabStatistics,
  getLabProfiles,
  getLabHistory,
  getLabRecommendations,
  compareLabModels,
  getLabEvaluation,
} from "../services/labService.js";

import ModelEvaluation from "../components/ModelEvaluation.jsx";

import useDocumentTitle from "../hooks/useDocumentTitle.js";


const algorithms = [

  {
    id: "popularity",
    name: "Popularity",
    description: "Popular products across customers",
  },

  {
    id: "content",
    name: "Content-Based",
    description: "TF-IDF and cosine similarity",
  },

  {
    id: "collaborative",
    name: "Collaborative",
    description: "Truncated SVD and latent factors",
  },

  {
    id: "hybrid",
    name: "Hybrid",
    description: "Dynamic weighted ensemble",
  },

];


function StatCard({ icon, label, value }) {

  return (

    <div className="rounded-2xl border border-gray-200 bg-white p-5 shadow-sm">

      <div className="mb-4 inline-flex rounded-xl bg-blue-50 p-3 text-blue-600">

        {icon}

      </div>

      <p className="text-2xl font-bold text-gray-900">

        {value}

      </p>

      <p className="mt-1 text-sm text-gray-500">

        {label}

      </p>

    </div>

  );

}


function WeightBar({ label, value, color }) {

  return (

    <div>

      <div className="mb-2 flex justify-between text-sm">

        <span className="font-medium text-gray-700">

          {label}

        </span>

        <span className="font-semibold text-gray-900">

          {(value * 100).toFixed(0)}%

        </span>

      </div>

      <div className="h-2.5 overflow-hidden rounded-full bg-gray-100">

        <div
          className={color}
          style={{
            width: `${value * 100}%`,
          }}
        />

      </div>

    </div>

  );

}


function AlgorithmComparison({ comparison }) {

  if (!comparison) {
    return null;
  }

  return (

    <section className="mt-10">

      <h2 className="flex items-center gap-3 text-2xl font-bold text-gray-900">

        <BarChart3 className="text-blue-600" />

        Algorithm Comparison

      </h2>

      <p className="mt-2 text-sm text-gray-500">

        Top five predictions from each algorithm
        for the selected customer.

      </p>

      <div className="mt-6 grid grid-cols-1 gap-5 md:grid-cols-2 xl:grid-cols-4">

        {algorithms.map((algorithm) => (

          <div
            key={algorithm.id}
            className="rounded-2xl border border-gray-200 bg-white p-5 shadow-sm"
          >

            <h3 className="text-lg font-bold text-gray-900">

              {algorithm.name}

            </h3>

            <div className="mt-4 space-y-4">

              {comparison.recommendations[
                algorithm.id
              ].map((item) => (

                <div
                  key={item.product_id}
                  className="border-b border-gray-100 pb-3"
                >

                  <p className="text-sm font-medium capitalize text-gray-800">

                    {item.rank}. {item.description}

                  </p>

                  <p className="mt-1 text-xs font-semibold text-blue-600">

                    Score: {item.score.toFixed(4)}

                  </p>

                </div>

              ))}

            </div>

          </div>

        ))}

      </div>

    </section>

  );

}


function PredictionPanel({
  profileId,
  algorithm,
  k,
}) {

  const [result, setResult] = useState(null);

  const [error, setError] = useState(false);


  useEffect(() => {

    const controller = new AbortController();

    async function loadPrediction() {

      try {

        const [
          history,
          recommendations,
          comparison,
        ] = await Promise.all([

          getLabHistory(
            profileId,
            controller.signal
          ),

          getLabRecommendations(
            profileId,
            algorithm,
            k,
            controller.signal
          ),

          compareLabModels(
            profileId,
            5,
            controller.signal
          ),

        ]);

        if (!controller.signal.aborted) {

          setResult({
            history,
            recommendations,
            comparison,
          });

        }

      } catch (error) {

        if (controller.signal.aborted) {
          return;
        }

        console.error(error);

        setError(true);

      }

    }

    loadPrediction();

    return () => controller.abort();

  }, [profileId, algorithm, k]);


  if (error) {

    return (

      <div
        role="alert"
        className="mt-8 rounded-2xl bg-red-50 p-6 text-red-700"
      >

        Unable to generate predictions.
        Please try again using the Generate button.

      </div>

    );

  }


  if (!result) {

    return (

      <div
        role="status"
        className="mt-8 rounded-2xl bg-white p-12 text-center"
      >

        <RefreshCw
          className="mx-auto mb-4 animate-spin text-blue-600"
          size={32}
        />

        <p className="text-gray-600">

          Generating model predictions...

        </p>

      </div>

    );

  }


  const {
    history,
    recommendations,
    comparison,
  } = result;


  return (

    <>

      <div className="mt-8 grid grid-cols-1 gap-6 lg:grid-cols-3">

        {/* Purchase history */}

        <section className="rounded-2xl border border-gray-200 bg-white p-6 shadow-sm">

          <h2 className="flex items-center gap-2 text-xl font-bold text-gray-900">

            <History
              className="text-blue-600"
              size={23}
            />

            Purchase History

          </h2>

          <p className="mt-2 text-sm text-gray-500">

            {history.count} previously purchased products

          </p>

          <div className="mt-5 max-h-96 space-y-3 overflow-y-auto pr-2">

            {history.items.map((item) => (

              <div
                key={item.product_id}
                className="rounded-xl bg-gray-50 p-3"
              >

                <p className="text-sm font-medium capitalize text-gray-800">

                  {item.description}

                </p>

                <p className="mt-1 text-xs text-gray-500">

                  ID: {item.product_id}

                </p>

              </div>

            ))}

          </div>


          {recommendations.weights && (

            <div className="mt-7 border-t border-gray-200 pt-6">

              <h3 className="mb-5 font-semibold text-gray-900">

                Hybrid Model Weights

              </h3>

              <div className="space-y-5">

                <WeightBar
                  label="Collaborative"
                  value={
                    recommendations.weights.collaborative
                  }
                  color="h-full rounded-full bg-blue-600"
                />

                <WeightBar
                  label="Content-Based"
                  value={
                    recommendations.weights.content
                  }
                  color="h-full rounded-full bg-violet-500"
                />

                <WeightBar
                  label="Popularity"
                  value={
                    recommendations.weights.popularity
                  }
                  color="h-full rounded-full bg-amber-500"
                />

              </div>

            </div>

          )}

        </section>


        {/* Generated recommendations */}

        <section className="rounded-2xl border border-gray-200 bg-white p-6 shadow-sm lg:col-span-2">

          <div className="flex flex-wrap items-center justify-between gap-4">

            <h2 className="flex items-center gap-2 text-xl font-bold text-gray-900">

              <Sparkles className="text-blue-600" />

              Top {recommendations.count} Recommendations

            </h2>

            <div className="flex items-center gap-2 rounded-full bg-green-50 px-4 py-2 text-sm font-semibold text-green-700">

              <Clock size={16} />

              {recommendations.inference_time_ms.toFixed(2)} ms

            </div>

          </div>

          <p className="mt-2 text-sm text-gray-500">

            Server-side inference time for the selected algorithm.

          </p>

          <div className="mt-6 space-y-4">

            {recommendations.items.map((item) => (

              <div
                key={item.product_id}
                className="rounded-2xl border border-gray-100 p-4 transition hover:border-blue-200 hover:bg-blue-50/30"
              >

                <div className="flex items-center gap-4">

                  <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-blue-100 font-bold text-blue-700">

                    {item.rank}

                  </div>

                  <div className="min-w-0 flex-1">

                    <h3 className="font-semibold capitalize text-gray-900">

                      {item.description}

                    </h3>

                    <p className="mt-1 text-xs text-gray-500">

                      Product ID: {item.product_id}

                    </p>

                  </div>

                  <span className="font-bold text-blue-600">

                    {item.score.toFixed(4)}

                  </span>

                </div>


                <div className="mt-4 h-2 overflow-hidden rounded-full bg-gray-100">

                  <div
                    className="h-full rounded-full bg-blue-600"
                    style={{
                      width: `${Math.min(
                        100,
                        Math.max(0, item.score * 100)
                      )}%`,
                    }}
                  />

                </div>


                {recommendations.algorithm === "hybrid" && (

                  <div className="mt-3 flex flex-wrap gap-x-5 gap-y-2 text-xs text-gray-500">

                    <span>
                      Collaborative:{" "}
                      {item.collaborative_score.toFixed(3)}
                    </span>

                    <span>
                      Content:{" "}
                      {item.content_score.toFixed(3)}
                    </span>

                    <span>
                      Popularity:{" "}
                      {item.popularity_score.toFixed(3)}
                    </span>

                  </div>

                )}

              </div>

            ))}

          </div>

          <p className="mt-5 text-xs leading-5 text-gray-500">

            Scores represent normalized ranking signals.
            They are not purchase probabilities.

          </p>

        </section>

      </div>


      <AlgorithmComparison
        comparison={comparison}
      />

    </>

  );

}


function RecommendationLab() {

  useDocumentTitle("Recommendation Lab");

  const [data, setData] = useState(null);

  const [error, setError] = useState(false);

  const [profileId, setProfileId] = useState(1);

  const [algorithm, setAlgorithm] = useState(
    "hybrid"
  );

  const [k, setK] = useState(10);

  const [request, setRequest] = useState({
    profileId: 1,
    algorithm: "hybrid",
    k: 10,
    version: 0,
  });


  useEffect(() => {

    const controller = new AbortController();

    async function loadLab() {

      try {

        const [
          statistics,
          profiles,
          evaluation,
        ] = await Promise.all([

          getLabStatistics(controller.signal),

          getLabProfiles(controller.signal),

          getLabEvaluation(controller.signal),

        ]);

        if (!controller.signal.aborted) {

          setData({
            statistics,
            profiles: profiles.profiles,
            evaluation,
          });

        }

      } catch (error) {

        if (controller.signal.aborted) {
          return;
        }

        console.error(error);

        setError(true);

      }

    }

    loadLab();

    return () => controller.abort();

  }, []);


  function generateRecommendations() {

    setRequest((previous) => ({
      profileId,
      algorithm,
      k,
      version: previous.version + 1,
    }));

  }


  if (error) {

    return (

      <main className="mx-auto max-w-3xl px-6 py-24 text-center">

        <h1 className="text-2xl font-bold text-gray-900">

          Recommendation Lab unavailable

        </h1>

        <p className="mt-4 text-gray-500">

          The backend may be starting up.
          Please retry in a moment.

        </p>

        <button
          type="button"
          onClick={() => window.location.reload()}
          className="mt-6 cursor-pointer rounded-xl bg-blue-600 px-6 py-3 text-white"
        >

          Try Again

        </button>

      </main>

    );

  }


  if (!data) {

    return (

      <main className="flex min-h-[60vh] flex-col items-center justify-center">

        <RefreshCw
          size={38}
          className="mb-5 animate-spin text-blue-600"
        />

        <p className="font-medium text-gray-600">

          Loading Recommendation Lab...

        </p>

        <p className="mt-2 text-sm text-gray-400">

          Initial startup may take a minute.

        </p>

      </main>

    );

  }


  const { statistics, profiles, evaluation } = data;


  return (

    <main className="min-h-screen bg-gray-50 pb-16">

      {/* Header */}

      <section className="bg-gradient-to-r from-blue-700 to-indigo-700 text-white">

        <div className="mx-auto max-w-7xl px-6 py-14">

          <div className="mb-5 inline-flex items-center gap-2 rounded-full bg-white/15 px-4 py-2 text-sm">

            <Brain size={18} />

            Machine Learning Playground

          </div>

          <h1 className="text-3xl font-bold tracking-tight sm:text-5xl">

            Recommendation Lab

          </h1>

          <p className="mt-5 max-w-3xl text-base leading-7 text-blue-100 sm:text-lg">

            Explore how different recommendation algorithms
            learn customer preferences and rank products
            using historical retail transactions.

          </p>

        </div>

      </section>


      <div className="mx-auto max-w-7xl px-6">

        {/* Statistics */}

        <section className="mt-8 grid grid-cols-2 gap-4 md:grid-cols-3 xl:grid-cols-5">

          <StatCard
            icon={<Users size={23} />}
            label="Training Customers"
            value={statistics.customers.toLocaleString()}
          />

          <StatCard
            icon={<Package size={23} />}
            label="Products"
            value={statistics.products.toLocaleString()}
          />

          <StatCard
            icon={<Activity size={23} />}
            label="Unique Interactions"
            value={statistics.interactions.toLocaleString()}
          />

          <StatCard
            icon={<Database size={23} />}
            label="Matrix Sparsity"
            value={`${statistics.sparsity}%`}
          />

          <StatCard
            icon={<Layers size={23} />}
            label="Latent Factors"
            value={statistics.latent_factors}
          />

        </section>


        {/* Configuration */}

        <section className="mt-8 rounded-3xl border border-gray-200 bg-white p-5 shadow-sm sm:p-8">

          <h2 className="text-2xl font-bold text-gray-900">

            Generate Recommendations

          </h2>

          <p className="mt-2 text-sm text-gray-500">

            Choose a historical customer profile and
            experiment with different algorithms.

          </p>


          <div className="mt-6 grid gap-5 sm:grid-cols-2">

            <label className="block">

              <span className="mb-2 block text-sm font-semibold text-gray-700">

                Customer Profile

              </span>

              <select
                value={profileId}
                onChange={(event) =>
                  setProfileId(Number(event.target.value))
                }
                className="w-full rounded-xl border border-gray-300 bg-white px-4 py-3"
              >

                {profiles.map((profile) => (

                  <option
                    key={profile.profile_id}
                    value={profile.profile_id}
                  >

                    {profile.name} — {profile.history_size} products

                  </option>

                ))}

              </select>

            </label>


            <label className="block">

              <span className="mb-2 block text-sm font-semibold text-gray-700">

                Number of Recommendations

              </span>

              <select
                value={k}
                onChange={(event) =>
                  setK(Number(event.target.value))
                }
                className="w-full rounded-xl border border-gray-300 bg-white px-4 py-3"
              >

                {[5, 10, 15, 20].map((number) => (

                  <option key={number} value={number}>

                    Top {number}

                  </option>

                ))}

              </select>

            </label>

          </div>


          <h3 className="mb-3 mt-7 text-sm font-semibold text-gray-700">

            Recommendation Algorithm

          </h3>

          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">

            {algorithms.map((item) => (

              <button
                key={item.id}
                type="button"
                aria-pressed={algorithm === item.id}
                onClick={() => setAlgorithm(item.id)}
                className={
                  algorithm === item.id

                    ? "cursor-pointer rounded-2xl border-2 border-blue-600 bg-blue-50 p-5 text-left"

                    : "cursor-pointer rounded-2xl border-2 border-gray-100 bg-white p-5 text-left transition hover:border-blue-200"
                }
              >

                <span className="block font-bold text-gray-900">

                  {item.name}

                </span>

                <span className="mt-2 block text-sm text-gray-500">

                  {item.description}

                </span>

              </button>

            ))}

          </div>


          <button
            type="button"
            onClick={generateRecommendations}
            className="mt-7 flex w-full cursor-pointer items-center justify-center gap-2 rounded-xl bg-blue-600 px-7 py-4 font-semibold text-white transition hover:bg-blue-700 sm:w-auto"
          >

            <Sparkles size={20} />

            Generate Recommendations

          </button>

        </section>


        <div className="mt-8 text-sm font-medium text-gray-600">

          Showing results for Customer{" "}
          {String(request.profileId).padStart(2, "0")}
          {" · "}
          {algorithms.find(
            (item) => item.id === request.algorithm
          )?.name}

        </div>


        <PredictionPanel
          key={request.version}
          profileId={request.profileId}
          algorithm={request.algorithm}
          k={request.k}
        />


        <ModelEvaluation evaluation={evaluation} />


        {/* Dataset attribution */}

        <section className="mt-10 rounded-2xl border border-blue-100 bg-blue-50 p-6">

          <h3 className="font-bold text-blue-900">

            About this demonstration

          </h3>

          <p className="mt-3 text-sm leading-7 text-blue-800">

            This interactive lab uses models trained on
            historical transactions from the UCI Online
            Retail dataset. The demonstration profiles
            are separate from live ShopSense customer
            accounts and shopping activity.

          </p>

          <a
            href="https://doi.org/10.24432/C5BW33"
            target="_blank"
            rel="noopener noreferrer"
            className="mt-4 inline-block text-sm font-semibold text-blue-700 underline"
          >

            Chen, D. (2015). Online Retail — UCI, CC BY 4.0

          </a>

        </section>

      </div>

    </main>

  );

}


export default RecommendationLab;