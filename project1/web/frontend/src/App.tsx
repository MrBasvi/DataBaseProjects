import React, { useEffect, useState } from 'react'
import { Layout, Input, Button, Card, Spin, Empty, Tag, Divider, Tooltip, Space, Select, Pagination } from 'antd'
import { SearchOutlined, ArrowLeftOutlined, LinkOutlined } from '@ant-design/icons'
import './App.css'

const { Header, Content } = Layout

type SearchItem = {
  id: number
  canonical_name: string
  description: string | null
  authors: string | null
  publisher: string | null
  year: number | null
  genre: string | null
}

type SearchResponse = {
  results: SearchItem[]
  total: number
  page: number
  limit: number
  total_pages: number
}

async function apiSearch(q: string, page = 1, genre: string | null = null): Promise<SearchResponse> {
  let url = `http://localhost:8000/search?q=${encodeURIComponent(q)}&page=${page}&limit=50`
  if (genre) {
    url += `&genre=${encodeURIComponent(genre)}`
  }
  const res = await fetch(url)
  if (!res.ok) return { results: [], total: 0, page: 1, limit: 50, total_pages: 0 }
  return res.json()
}

async function apiGenres(): Promise<string[]> {
  const res = await fetch('http://localhost:8000/genres')
  if (!res.ok) return []
  const data = await res.json()
  return data.genres || []
}

async function apiProduct(id: number) {
  const res = await fetch(`http://localhost:8000/product/${id}`)
  if (!res.ok) throw new Error('Not found')
  return res.json()
}

function ProductView({ id, onBack }: { id: number; onBack: () => void }) {
  const [data, setData] = useState<any>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    setLoading(true)
    apiProduct(id)
      .then(setData)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false))
  }, [id])

  if (error) return (
    <Layout className="min-h-screen">
      <Header className="h-16 flex items-center" style={{ background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' }}>
        <Button 
          type="text" 
          icon={<ArrowLeftOutlined />} 
          onClick={onBack}
          className="text-white hover:text-white text-lg"
        >
          Back
        </Button>
      </Header>
      <Content className="p-8">
        <Card className="max-w-4xl mx-auto" style={{ borderColor: '#ff4d4f', borderWidth: 2 }}>
          <p style={{ color: '#ff4d4f' }}>Error: {error}</p>
        </Card>
      </Content>
    </Layout>
  )

  if (loading) return (
    <Layout className="min-h-screen flex items-center justify-center">
      <Spin size="large" />
    </Layout>
  )

  if (!data) return <Empty />

  const p = data.product
  const offers = data.offers || []
  const attrs = data.attributes || []

  return (
    <Layout className="min-h-screen">
      <Header className="h-16 flex items-center" style={{ background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' }}>
        <Button 
          type="text" 
          icon={<ArrowLeftOutlined />} 
          onClick={onBack}
          className="text-white hover:text-white text-lg"
        >
          Back
        </Button>
      </Header>
      <Content className="p-8" style={{ background: '#f9fafb' }}>
        <div className="max-w-5xl mx-auto">
          <Card className="shadow-lg">
            <h1 className="text-5xl font-bold mb-6" style={{ color: '#667eea' }}>{p.canonical_name}</h1>
            
            <div className="mb-6 pb-6 border-b">
              <Space wrap size="large">
                {p.authors && (
                  <div>
                    <div className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-1">Author</div>
                    <div className="font-medium">{p.authors}</div>
                  </div>
                )}
                {p.publisher && (
                  <div>
                    <div className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-1">Publisher</div>
                    <div className="font-medium">{p.publisher}</div>
                  </div>
                )}
                {p.year && (
                  <div>
                    <div className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-1">Year</div>
                    <div className="font-medium">{p.year}</div>
                  </div>
                )}
                {p.genre && (
                  <Tag color="purple">{p.genre}</Tag>
                )}
              </Space>
            </div>

            {p.isbn && (
              <div className="mb-6 pb-6 border-b">
                <div className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-1">ISBN</div>
                <div className="font-mono text-lg">{p.isbn}</div>
              </div>
            )}

            {p.description && (
              <div className="mb-8">
                <h2 className="text-xl font-semibold mb-3">Описание</h2>
                <p className="text-gray-700 leading-relaxed text-base whitespace-pre-line">{p.description}</p>
              </div>
            )}

            {attrs.length > 0 && (
              <div className="mb-8">
                <h2 className="text-xl font-semibold mb-4">Характеристики</h2>
                <div className="grid grid-cols-2 gap-4">
                  {attrs.map((a: any, i: number) => (
                    <Card key={i} size="small" className="hover:shadow-md transition">
                      <div className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-2">
                        {a.attribute_name}
                      </div>
                      <div className="font-medium text-base">{a.attribute_value}</div>
                    </Card>
                  ))}
                </div>
              </div>
            )}

            {offers.length > 0 && (
              <div className="mb-8">
                <h2 className="text-xl font-semibold mb-4">Где купить ({offers.length})</h2>
                <div className="space-y-3">
                  {offers.map((o: any) => (
                    <Card 
                      key={o.id} 
                      hoverable
                      onClick={() => window.open(o.url, '_blank')}
                      style={{ cursor: 'pointer' }}
                      className="hover:shadow-lg transition"
                    >
                      <div className="flex justify-between items-center">
                        <div className="flex-1">
                          <div className="flex items-center justify-between mb-2">
                            <h3 className="font-semibold text-lg" style={{ color: '#667eea' }}>
                              {o.website_name}
                            </h3>
                            {o.price && (
                              <span className="text-2xl font-bold" style={{ color: '#10b981' }}>
                                {o.price} ₽
                              </span>
                            )}
                          </div>
                          <p className="text-gray-500 text-sm truncate">{o.url}</p>
                        </div>
                        <LinkOutlined className="text-2xl ml-4" style={{ color: '#667eea' }} />
                      </div>
                    </Card>
                  ))}
                </div>
              </div>
            )}
          </Card>
        </div>
      </Content>
    </Layout>
  )
}

export default function App() {
  const [q, setQ] = useState('')
  const [results, setResults] = useState<SearchItem[]>([])
  const [filteredResults, setFilteredResults] = useState<SearchItem[]>([])
  const [pid, setPid] = useState<number | null>(null)
  const [loading, setLoading] = useState(false)
  const [selectedGenre, setSelectedGenre] = useState<string | null>(null)
  const [currentPage, setCurrentPage] = useState(1)
  const [totalPages, setTotalPages] = useState(0)
  const [total, setTotal] = useState(0)
  const [allGenres, setAllGenres] = useState<string[]>([])

  // Загрузка всех жанров при запуске
  useEffect(() => {
    apiGenres().then(setAllGenres)
  }, [])

  const genres = allGenres.map(g => ({ label: g, value: g }))

  // Фильтровать результаты по жанру
  useEffect(() => {
    setFilteredResults(results)
  }, [results])

  const handleSearch = (query: string, page = 1, genre: string | null = null) => {
    setLoading(true)
    setSelectedGenre(genre)
    apiSearch(query, page, genre).then((res) => {
      setResults(res.results)
      setTotal(res.total)
      setCurrentPage(res.page)
      setTotalPages(res.total_pages)
      setLoading(false)
    })
  }

  const handlePageChange = (page: number) => {
    handleSearch(q, page, selectedGenre)
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  useEffect(() => {
    handleSearch('')
  }, [])

  return (
    <Layout className="min-h-screen page-gradient">
      {!pid ? (
        <>
          <Header 
            className="h-auto py-10 flex items-center justify-center shadow-xl header-gradient"
          >
            <div className="text-center text-white">
              <h1 className="text-6xl font-bold mb-3">📚 Encyclopedias</h1>
              <p className="text-xl opacity-95">Search across 3,225+ books from Internet Archive, OpenLibrary & CrossRef</p>
            </div>
          </Header>

          <Content className="p-8">
            <div className="max-w-5xl mx-auto">
              <Card className="shadow-2xl mb-8 rounded-xl overflow-hidden">
                <div className="bg-white">
                  <div className="search-row">
                    <Input
                      size="large"
                      placeholder="Search by title, author, or publisher..."
                      value={q}
                      onChange={(e) => setQ(e.target.value)}
                      onPressEnter={() => handleSearch(q)}
                      prefix={<SearchOutlined style={{ color: '#667eea', fontSize: '18px' }} />}
                      className="rounded-lg search-input"
                    />
                    <Button 
                      type="primary" 
                      size="large"
                      className="search-button"
                      onClick={() => handleSearch(q)}
                      icon={<SearchOutlined />}
                      className="px-8 font-semibold"
                    >
                      Search
                    </Button>
                  </div>

                  {genres.length > 0 && (
                    <div className="genre-row">
                      <span className="text-gray-700 font-semibold">Filter by genre:</span>
                      <Select
                        placeholder="All genres"
                        style={{ width: 250 }}
                        size="large"
                        value={selectedGenre}
                        onChange={(value) => {
                          handleSearch(q, 1, value)
                        }}
                        allowClear
                        options={genres}
                      />
                    </div>
                  )}
                </div>
              </Card>

              {loading && (
                <div className="text-center py-16">
                  <Spin size="large" />
                </div>
              )}

              {!loading && filteredResults.length === 0 && q && (
                <Card className="shadow-xl rounded-xl bg-white opacity-95">
                  <Empty 
                    description={selectedGenre ? `No results in "${selectedGenre}"` : `No results for "${q}"`}
                    style={{ marginTop: 48, marginBottom: 48 }}
                  />
                </Card>
              )}

              {!loading && filteredResults.length === 0 && !q && !selectedGenre && (
                <Card className="shadow-xl rounded-xl bg-white opacity-95">
                  <Empty 
                    description="Start typing to search"
                    style={{ marginTop: 48, marginBottom: 48 }}
                  />
                </Card>
              )}

              <div className="results-grid">
                {filteredResults.map((r) => (
                  <Card 
                    key={r.id}
                    hoverable
                    onClick={() => setPid(r.id)}
                    className="shadow-lg hover:shadow-2xl transition rounded-xl overflow-hidden cursor-pointer result-card"
                  >
                    <h2 className="text-2xl font-bold mb-3" style={{ color: '#667eea' }}>
                      {r.canonical_name}
                    </h2>
                    
                    <Space wrap size="middle" className="mb-4">
                      {r.authors && <Tag color="blue">{r.authors}</Tag>}
                      {r.year && <Tag color="cyan">{r.year}</Tag>}
                      {r.genre && <Tag color="purple" style={{ fontSize: '13px', padding: '4px 12px' }}>{r.genre}</Tag>}
                    </Space>

                    {r.description && (
                      <p className="text-gray-600 line-clamp-2 text-base">{r.description}</p>
                    )}
                  </Card>
                ))}
              </div>

              {!loading && !selectedGenre && totalPages > 1 && (
                <div className="flex justify-center mt-8">
                  <Pagination
                    current={currentPage}
                    total={total}
                    pageSize={50}
                    onChange={handlePageChange}
                    showSizeChanger={false}
                    showTotal={(total, range) => `${range[0]}-${range[1]} из ${total}`}
                    style={{ marginBottom: '2rem' }}
                  />
                </div>
              )}

              {!loading && filteredResults.length > 0 && (
                <div className="text-center mt-8 text-white font-semibold text-lg">
                  {selectedGenre 
                    ? `Показано ${filteredResults.length} результатов в "${selectedGenre}"` 
                    : `Показано ${filteredResults.length} из ${total} результатов`
                  }
                </div>
              )}
            </div>
          </Content>
        </>
      ) : (
        <ProductView id={pid} onBack={() => setPid(null)} />
      )}
    </Layout>
  )
}
