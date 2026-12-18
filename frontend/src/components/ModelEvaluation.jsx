import { useState } from "react";

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";


const metrics = [
  "Precision@10",
  "Recall@10",
  "HitRate@10",
  "NDCG@10",
  "Coverage@10",
];


const metricDescriptions = {

  "Precision@10":
    "Fraction of recommended products purchased in the evaluation period.",

  "Recall@10":
    "Fraction of eligible future purchases successfully recommended.",

  "HitRate@10":
    "Customers receiving at least one relevant recommendation.",

  "NDCG@10":
    "Ranking quality, giving greater importance to relevant products near the top.",

  "Coverage@10":
    "Fraction of the training catalogue recommended across evaluated customers.",

};


function ModelEvaluation({ evaluation }) {

  const [metric, setMetric] = useState(
    "NDCG@10"
  );

  if (!evaluation?.models?.length) {
    return null;
  }

  const isNdcg = metric === "NDCG@10";

  const chartData = evaluation.models.map(
    (model) => ({

      name: model.Model,

      value: Number(
        (
          model[metric] * (isNdcg ? 1 : 100)
        ).toFixed(isNdcg ? 4 : 2)
      ),

    })
  );

  const popularity = evaluation.models.find(
    (model) => model.Model === "Popularity"
  );

  const hybrid = evaluation.models.find(
    (model) => model.Model === "Hybrid"
  );

  const improvement =
    popularity?.[metric] > 0 && hybrid
      ? (
          (
            hybrid[metric] - popularity[metric]
          ) / popularity[metric]
        ) * 100
      : null;


  return (

    <section className="mt-10 rounded-3xl border border-gray-200 bg-white p-5 sm:p-8 shadow-sm">

      <div className="flex flex-wrap items-center justify-between gap-4">

        <div>

          <h2 className="text-2xl font-bold text-gray-900">
            Model Performance
          </h2>

          <p className="mt-2 text-sm text-gray-500">
            Offline evaluation using a chronological holdout.
          </p>

        </div>

        <select
          value={metric}
          onChange={(event) =>
            setMetric(event.target.value)
          }
          aria-label="Evaluation metric"
          className="rounded-xl border border-gray-300 px-4 py-3 text-sm font-medium"
        >

          {metrics.map((item) => (

            <option key={item} value={item}>
              {item}
            </option>

          ))}

        </select>

      </div>


      <p className="mt-5 text-sm text-gray-600">

        {metricDescriptions[metric]}

      </p>


      <div className="mt-8 h-80 w-full">

        <ResponsiveContainer width="100%" height="100%">

          <BarChart
            data={chartData}
            margin={{
              top: 20,
              right: 10,
              left: 0,
              bottom: 35,
            }}
          >

            <CartesianGrid
              strokeDasharray="3 3"
              vertical={false}
            />

            <XAxis
              dataKey="name"
              tick={{ fontSize: 11 }}
              angle={-15}
              textAnchor="end"
              interval={0}
            />

            <YAxis
              tick={{ fontSize: 12 }}
              width={55}
              tickFormatter={(value) =>
                isNdcg ? value : `${value}%`
              }
            />

            <Tooltip
              formatter={(value) => [
                isNdcg ? value : `${value}%`,
                metric,
              ]}
            />

            <Bar
              dataKey="value"
              fill="#2563eb"
              radius={[8, 8, 0, 0]}
              maxBarSize={85}
            />

          </BarChart>

        </ResponsiveContainer>

      </div>


      {improvement !== null && (

        <div className="mt-4 rounded-2xl bg-blue-50 p-5">

          <p className="font-semibold text-blue-800">

            Hybrid vs popularity baseline

          </p>

          <p className="mt-1 text-2xl font-bold text-blue-700">

            {improvement >= 0 ? "+" : ""}
            {improvement.toFixed(2)}%

          </p>

          <p className="mt-1 text-sm text-blue-700">

            Relative change in {metric}

          </p>

        </div>

      )}


      <div className="mt-8 overflow-x-auto">

        <table className="w-full text-left text-sm">

          <thead>

            <tr className="border-b bg-gray-50">

              <th className="px-4 py-4">
                Model
              </th>

              {metrics.map((item) => (

                <th
                  key={item}
                  className="whitespace-nowrap px-4 py-4"
                >
                  {item}
                </th>

              ))}

            </tr>

          </thead>

          <tbody>

            {evaluation.models.map((model) => (

              <tr
                key={model.Model}
                className={
                  model.Model === "Hybrid"
                    ? "border-b bg-blue-50 font-semibold text-blue-800"
                    : "border-b text-gray-700"
                }
              >

                <td className="whitespace-nowrap px-4 py-4">

                  {model.Model}

                </td>

                {metrics.map((item) => (

                  <td key={item} className="px-4 py-4">

                    {item === "NDCG@10"

                      ? model[item].toFixed(4)

                      : `${(model[item] * 100).toFixed(2)}%`

                    }

                  </td>

                ))}

              </tr>

            ))}

          </tbody>

        </table>

      </div>


      <p className="mt-5 text-xs leading-6 text-gray-500">

        Evaluated on{" "}
        {evaluation.models[0].EvaluatedUsers.toLocaleString()}
        {" "}returning customers. Previously purchased
        products and products outside the training
        catalogue were excluded.

      </p>

    </section>

  );

}


export default ModelEvaluation;