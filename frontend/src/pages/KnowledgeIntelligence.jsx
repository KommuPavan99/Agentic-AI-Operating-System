
import { useCallback, useEffect, useState } from "react";

import {
  BookOpen,
  Database,
  FileText,
  Search,
  Upload,
  RefreshCw,
  Layers,
  Sparkles,
  AlertCircle,
  CheckCircle2
} from "lucide-react";

const API_BASE_URL = "http://127.0.0.1:8000/api/v1/requests";

export default function KnowledgeIntelligence() {

  // Document ingestion state
  const [title, setTitle] = useState("");
  const [category, setCategory] = useState("General");
  const [content, setContent] = useState("");

  const [ingesting, setIngesting] = useState(false);
  const [ingestionMessage, setIngestionMessage] = useState(null);

  // Knowledge search state
  const [query, setQuery] = useState("");
  const [topK, setTopK] = useState(5);
  const [searchCategory, setSearchCategory] = useState("");

  const [searching, setSearching] = useState(false);
  const [searchResults, setSearchResults] = useState([]);
  const [searchMessage, setSearchMessage] = useState(null);

  // Statistics state
  const [statistics, setStatistics] = useState(null);
  const [loadingStats, setLoadingStats] = useState(false);

  // Fetch knowledge statistics
  const fetchStatistics = useCallback(async () => {

    setLoadingStats(true);

    try {

      const response = await fetch(
        `${API_BASE_URL}/knowledge/stats`
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Unable to retrieve knowledge statistics."
        );
      }

      setStatistics(data.statistics);

    } catch (error) {

      console.error("Knowledge statistics error:", error);

    } finally {

      setLoadingStats(false);

    }

  }, []);

  useEffect(() => {
    fetchStatistics();
  }, [fetchStatistics]);

  // Ingest knowledge document
  const handleIngest = async (event) => {

    event.preventDefault();

    setIngestionMessage(null);

    if (!title.trim() || !content.trim()) {

      setIngestionMessage({
        type: "error",
        text: "Please provide a document title and content."
      });

      return;
    }

    setIngesting(true);

    try {

      const response = await fetch(
        `${API_BASE_URL}/knowledge/ingest`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "Accept": "application/json"
          },
          body: JSON.stringify({
            title: title.trim(),
            content: content.trim(),
            category: category.trim() || "General"
          })
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : JSON.stringify(data.detail || "Document ingestion failed.")
        );
      }

      setIngestionMessage({
        type: "success",
        text: `${data.message} ${data.document?.total_chunks ?? 0} chunks indexed.`
      });

      setTitle("");
      setCategory("General");
      setContent("");

      await fetchStatistics();

    } catch (error) {

      console.error("Knowledge ingestion error:", error);

      setIngestionMessage({
        type: "error",
        text: error.message || "Unable to ingest document."
      });

    } finally {

      setIngesting(false);

    }

  };

  // Search knowledge repository
  const handleSearch = async (event) => {

    event.preventDefault();

    setSearchMessage(null);
    setSearchResults([]);

    if (!query.trim()) {

      setSearchMessage({
        type: "error",
        text: "Please enter a search query."
      });

      return;
    }

    setSearching(true);

    try {

      const response = await fetch(
        `${API_BASE_URL}/knowledge/search`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "Accept": "application/json"
          },
          body: JSON.stringify({
            query: query.trim(),
            top_k: Number(topK),
            category: searchCategory.trim() || null
          })
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : JSON.stringify(data.detail || "Knowledge search failed.")
        );
      }

      setSearchResults(data.results || []);

      if (!data.results || data.results.length === 0) {

        setSearchMessage({
          type: "info",
          text: "No relevant knowledge was found. Try another query or ingest more documents."
        });

      } else {

        setSearchMessage({
          type: "success",
          text: `Found ${data.total_results} relevant knowledge chunks.`
        });

      }

    } catch (error) {

      console.error("Knowledge search error:", error);

      setSearchMessage({
        type: "error",
        text: error.message || "Unable to search knowledge."
      });

    } finally {

      setSearching(false);

    }

  };

  const getScoreLabel = (score) => {
    return `${(Number(score) * 100).toFixed(1)}%`;
  };

  return (

    <div className="dashboard knowledge-page">

      {/* Page Heading */}
      <div className="page-heading">

        <div>

          <div className="eyebrow">
            PHASE 2 · COMPONENT 07
          </div>

          <h1>Knowledge Intelligence Engine</h1>

          <p>
            Ingest, organize and retrieve knowledge using semantic
            search and vector embeddings.
          </p>

        </div>

        <div className="live-indicator">
          <span className="status-dot" />
          Knowledge Engine
        </div>

      </div>

      {/* Statistics */}
      <section className="knowledge-stats-grid">

        <div className="knowledge-stat-card">

          <div className="knowledge-stat-icon">
            <Database size={23} />
          </div>

          <div>
            <p>Indexed Knowledge Chunks</p>

            <h2>
              {loadingStats
                ? "..."
                : statistics?.total_indexed_chunks ?? 0}
            </h2>
          </div>

        </div>

        <div className="knowledge-stat-card">

          <div className="knowledge-stat-icon">
            <Layers size={23} />
          </div>

          <div>
            <p>Vector Database</p>
            <h2>ChromaDB</h2>
          </div>

        </div>

        <div className="knowledge-stat-card">

          <div className="knowledge-stat-icon">
            <Sparkles size={23} />
          </div>

          <div>
            <p>Embedding Model</p>
            <h2>MiniLM-L6-v2</h2>
          </div>

        </div>

        <button
          type="button"
          className="knowledge-refresh-button"
          onClick={fetchStatistics}
          disabled={loadingStats}
        >
          <RefreshCw
            size={17}
            className={loadingStats ? "spin" : ""}
          />
          Refresh
        </button>

      </section>

      {/* Main Content */}
      <div className="knowledge-main-grid">

        {/* Document Ingestion */}
        <section className="knowledge-panel">

          <div className="knowledge-panel-heading">

            <div className="knowledge-panel-icon">
              <Upload size={21} />
            </div>

            <div>
              <h2>Knowledge Ingestion</h2>
              <p>
                Add information to your knowledge repository.
              </p>
            </div>

          </div>

          <form onSubmit={handleIngest}>

            <div className="knowledge-form-group">

              <label>Document Title</label>

              <input
                type="text"
                placeholder="Enter document title"
                value={title}
                onChange={(event) => setTitle(event.target.value)}
                required
              />

            </div>

            <div className="knowledge-form-group">

              <label>Category</label>

              <input
                type="text"
                placeholder="e.g. Artificial Intelligence"
                value={category}
                onChange={(event) => setCategory(event.target.value)}
              />

            </div>

            <div className="knowledge-form-group">

              <label>Document Content</label>

              <textarea
                placeholder="Enter the knowledge document content..."
                value={content}
                onChange={(event) => setContent(event.target.value)}
                rows={9}
                required
              />

              <small>
                Content will be cleaned, divided into chunks,
                converted into embeddings and stored in ChromaDB.
              </small>

            </div>

            {ingestionMessage && (

              <div className={`knowledge-message ${ingestionMessage.type}`}>

                {ingestionMessage.type === "success"
                  ? <CheckCircle2 size={17} />
                  : <AlertCircle size={17} />}

                <span>{ingestionMessage.text}</span>

              </div>

            )}

            <button
              type="submit"
              className="knowledge-primary-button"
              disabled={ingesting}
            >

              {ingesting ? (
                <>
                  <RefreshCw size={17} className="spin" />
                  Indexing Document...
                </>
              ) : (
                <>
                  <Upload size={17} />
                  Ingest Knowledge
                </>
              )}

            </button>

          </form>

        </section>

        {/* Semantic Search */}
        <section className="knowledge-panel">

          <div className="knowledge-panel-heading">

            <div className="knowledge-panel-icon">
              <Search size={21} />
            </div>

            <div>
              <h2>Semantic Knowledge Search</h2>
              <p>
                Retrieve information based on meaning and context.
              </p>
            </div>

          </div>

          <form onSubmit={handleSearch}>

            <div className="knowledge-form-group">

              <label>Search Query</label>

              <textarea
                placeholder="Ask something about your indexed knowledge..."
                value={query}
                onChange={(event) => setQuery(event.target.value)}
                rows={4}
                required
              />

            </div>

            <div className="knowledge-search-options">

              <div className="knowledge-form-group">

                <label>Maximum Results</label>

                <select
                  value={topK}
                  onChange={(event) => setTopK(event.target.value)}
                >

                  {[1, 3, 5, 10, 15, 20].map((value) => (
                    <option key={value} value={value}>
                      {value} Results
                    </option>
                  ))}

                </select>

              </div>

              <div className="knowledge-form-group">

                <label>Category Filter</label>

                <input
                  type="text"
                  placeholder="All categories"
                  value={searchCategory}
                  onChange={(event) => setSearchCategory(event.target.value)}
                />

              </div>

            </div>

            <button
              type="submit"
              className="knowledge-primary-button"
              disabled={searching}
            >

              {searching ? (
                <>
                  <RefreshCw size={17} className="spin" />
                  Searching Knowledge...
                </>
              ) : (
                <>
                  <Search size={17} />
                  Search Knowledge
                </>
              )}

            </button>

          </form>

          {/* Search Results */}
          <div className="knowledge-results">

            <div className="knowledge-results-heading">
              <h3>Search Results</h3>

              <span>
                {searchResults.length} RESULTS
              </span>
            </div>

            {searchMessage && (

              <div className={`knowledge-message ${searchMessage.type}`}>

                {searchMessage.type === "success"
                  ? <CheckCircle2 size={17} />
                  : <AlertCircle size={17} />}

                <span>{searchMessage.text}</span>

              </div>

            )}

            {searchResults.map((result, index) => (

              <article
                className="knowledge-result-card"
                key={`${result.document_id}-${index}`}
              >

                <div className="knowledge-result-top">

                  <div className="knowledge-result-title">

                    <FileText size={18} />

                    <h4>{result.document_title}</h4>

                  </div>

                  <span className="knowledge-relevance">
                    {getScoreLabel(result.relevance_score)}
                  </span>

                </div>

                <span className="knowledge-category">
                  {result.category}
                </span>

                <p>{result.content}</p>

                <small>
                  Document ID: {result.document_id}
                </small>

              </article>

            ))}

            {!searching && searchResults.length === 0 && !searchMessage && (

              <div className="knowledge-empty-state">
                <Search size={27} />
                <p>
                  Your search results will appear here.
                </p>
              </div>

            )}

          </div>

        </section>

      </div>

      {/* Engine Architecture */}
      <section className="knowledge-architecture">

        <div className="knowledge-panel-heading">

          <div className="knowledge-panel-icon">
            <BookOpen size={21} />
          </div>

          <div>
            <h2>Knowledge Processing Pipeline</h2>
            <p>
              How information moves through the Knowledge Intelligence Engine.
            </p>
          </div>

        </div>

        <div className="knowledge-pipeline">

          {[
            "Document Processing",
            "Text Chunking",
            "Embedding Generation",
            "Vector Storage",
            "Semantic Retrieval"
          ].map((step, index) => (

            <div className="knowledge-pipeline-step" key={step}>

              <span>{String(index + 1).padStart(2, "0")}</span>

              <p>{step}</p>

            </div>

          ))}

        </div>

      </section>

    </div>

  );

}
