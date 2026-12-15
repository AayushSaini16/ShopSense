import { useState } from "react";


function ProductImage({
  src,
  alt,
  className = "",
  imageClassName = "",
  loading = "lazy",
}) {

  return (
    <ImageContent
      key={src}
      src={src}
      alt={alt}
      className={className}
      imageClassName={imageClassName}
      loading={loading}
    />
  );

}


function ImageContent({
  src,
  alt,
  className,
  imageClassName,
  loading,
}) {

  const [status, setStatus] = useState(
    src ? "loading" : "error"
  );


  return (

    <div
      className={`relative overflow-hidden bg-gray-100 ${className}`}
    >

      {/* Loading Skeleton */}

      {status === "loading" && (

        <div
          aria-hidden="true"
          className="absolute inset-0 bg-gray-200 animate-pulse"
        />

      )}


      {/* Actual Product Image */}

      {status !== "error" && (

        <img
          src={src}
          alt={alt}
          loading={loading}
          onLoad={() => setStatus("loaded")}
          onError={() => setStatus("error")}
          className={`w-full h-full object-cover transition-all duration-500
            ${
              status === "loaded"
                ? "opacity-100"
                : "opacity-0"
            }
            ${imageClassName}`}
        />

      )}


      {/* Fallback Image */}

      {status === "error" && (

        <div
          role="img"
          aria-label={`${alt} image unavailable`}
          className="absolute inset-0 flex flex-col items-center justify-center bg-gray-100 text-gray-400 gap-3"
        >

          <svg
            xmlns="http://www.w3.org/2000/svg"
            width="44"
            height="44"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="1.5"
            strokeLinecap="round"
            strokeLinejoin="round"
            aria-hidden="true"
          >

            <rect
              x="3"
              y="3"
              width="18"
              height="18"
              rx="3"
            />

            <circle
              cx="8.5"
              cy="8.5"
              r="1.5"
            />

            <path d="M21 15l-5-5L5 21" />

          </svg>

          <span className="text-xs font-medium">

            Image unavailable

          </span>

        </div>

      )}

    </div>

  );

}

export default ProductImage;