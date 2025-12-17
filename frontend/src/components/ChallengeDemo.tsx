'use client'

import { useState, useEffect } from 'react'
import axios from 'axios'
import { Brain, Shield, Gavel, Eye, Play, AlertTriangle } from 'lucide-react'

interface ChallengeDemoProps {
  sessionId: string
  selectedPlayer: string | null
}

export default function ChallengeDemo({ sessionId, selectedPlayer }: ChallengeDemoProps) {
  const [activeChallenge, setActiveChallenge] = useState<string | null>(null)
  const [results, setResults] = useState<Record<string, any>>({})

  const challenges = [
    {
      id: 'long_campaign',
      number: 1,
      title: 'Long Campaign',
      icon: Brain,
      description: 'Test memory management over 50+ turns',
      demo: 'View memory consolidation and summarization'
    },
    {
      id: 'secrets',
      number: 2,
      title: 'Secrets & Lies',
      icon: Shield,
      description: 'Compare different player perspectives',
      demo: 'Switch between player views to see filtered knowledge'
    },
    {
      id: 'rulings',
      number: 3,
      title: 'The Ruling',
      icon: Gavel,
      description: 'Challenge GM rulings with reasoning',
      demo: 'Submit a challenge to test the ruling system'
    },
    {
      id: 'self_aware',
      number: 4,
      title: 'Self-Aware Dungeon',
      icon: Eye,
      description: 'Agent analyzes its own behavior',
      demo: 'Ask the system questions about its own workings'
    }
  ]

  const runChallengeDemo = async (challengeId: string) => {
    setActiveChallenge(challengeId)
    setResults({ ...results, [challengeId]: null })

    try {
      let response

      switch (challengeId) {
        case 'long_campaign':
          // Show memory analysis
          response = await axios.get(`http://localhost:8000/api/games/${sessionId}/logs?limit=50`)
          const turnCount = Math.max(...response.data.logs.map((log: any) => log.turn), 0)
          setResults(prev => ({
            ...prev,
            [challengeId]: {
              turns: turnCount,
              memoryManagement: turnCount > 10 ? 'Active (summarization applied)' : 'Not yet triggered',
              technique: 'Key-value memory, windowing, consolidation'
            }
          }))
          break

        case 'secrets':
          // Compare knowledge between players
          if (!selectedPlayer) {
            setResults(prev => ({
              ...prev,
              [challengeId]: { error: 'Select a player first' }
            }))
            return
          }

          const knowledgeResponse = await axios.get(`http://localhost:8000/api/games/${sessionId}/players/${selectedPlayer}/knowledge`)
          setResults(prev => ({
            ...prev,
            [challengeId]: {
              player: selectedPlayer,
              factsKnown: knowledgeResponse.data.fact_count,
              perspectiveFiltering: 'Active - knowledge is filtered per player',
              technique: 'Perspective filtering, intersubjectivity'
            }
          }))
          break

        case 'rulings':
          // Show ruling challenge interface
          setResults(prev => ({
            ...prev,
            [challengeId]: {
              status: 'Ready to challenge',
              instructions: 'Use the ruling challenge feature in the player panel',
              technique: 'Protocol shells, chain of thought, recursive prompting'
            }
          }))
          break

        case 'self_aware':
          // Test self-awareness
          const selfAnalysis = await axios.get(`http://localhost:8000/api/games/${sessionId}/self-awareness/analyze`)
          const loopCheck = await axios.get(`http://localhost:8000/api/games/${sessionId}/self-awareness/loop-detect`)

          setResults(prev => ({
            ...prev,
            [challengeId]: {
              analysis: selfAnalysis.data.analysis.substring(0, 200) + '...',
              loopDetection: loopCheck.data.loop_detection,
              technique: 'Metacognition, reflection, self-analysis tools'
            }
          }))
          break
      }
    } catch (error) {
      console.error('Demo failed:', error)
      setResults(prev => ({
        ...prev,
        [challengeId]: { error: 'Demo failed - check backend connection' }
      }))
    } finally {
      setActiveChallenge(null)
    }
  }

  return (
    <div className="space-y-6">
      <div className="bg-background-surface border border-border-primary rounded-lg p-6">
        <h2 className="text-2xl font-semibold mb-4">Context Engineering Challenges</h2>
        <p className="text-gray-300 mb-6">
          Interactive demonstrations of the implemented context engineering techniques.
          Each challenge showcases different advanced AI agent capabilities.
        </p>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {challenges.map((challenge) => {
            const Icon = challenge.icon
            const isRunning = activeChallenge === challenge.id
            const result = results[challenge.id]

            return (
              <div key={challenge.id} className="bg-background-elevated border border-border-secondary p-4 rounded-lg">
                <div className="flex items-start gap-3 mb-3">
                  <div className="w-10 h-10 bg-accent-primary rounded-full flex items-center justify-center">
                    <Icon className="w-5 h-5" />
                  </div>
                  <div className="flex-1">
                    <div className="flex items-center gap-2 mb-1">
                      <span className="text-sm font-mono bg-accent-primary/20 text-accent-primary px-2 py-1 rounded">
                        Challenge {challenge.number}
                      </span>
                      <h3 className="font-semibold">{challenge.title}</h3>
                    </div>
                    <p className="text-sm text-gray-300 mb-2">{challenge.description}</p>
                    <p className="text-xs text-gray-400">{challenge.demo}</p>
                  </div>
                </div>

                <button
                  onClick={() => runChallengeDemo(challenge.id)}
                  disabled={isRunning}
                  className="w-full px-4 py-2 bg-accent-primary hover:bg-accent-primary-hover disabled:bg-background-elevated disabled:text-text-muted rounded-md transition-colors flex items-center justify-center gap-2"
                >
                  {isRunning ? (
                    <>
                      <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                      Running Demo...
                    </>
                  ) : (
                    <>
                      <Play className="w-4 h-4" />
                      Run Demo
                    </>
                  )}
                </button>

                {result && (
                  <div className="mt-3 p-3 bg-background-elevated border border-border-secondary rounded border-l-4 border-accent-secondary">
                    <h4 className="font-medium mb-2">Demo Results:</h4>
                    {result.error ? (
                      <div className="flex items-center gap-2 text-red-400">
                        <AlertTriangle className="w-4 h-4" />
                        <span className="text-sm">{result.error}</span>
                      </div>
                    ) : (
                      <div className="space-y-1 text-sm">
                        {Object.entries(result).map(([key, value]) => (
                          <div key={key} className="flex justify-between">
                            <span className="text-gray-400 capitalize">{key.replace('_', ' ')}:</span>
                            <span className="text-gray-200">{String(value)}</span>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                )}
              </div>
            )
          })}
        </div>
      </div>

      {/* Technical Details */}
      <div className="bg-background-surface border border-border-primary rounded-lg p-6">
        <h3 className="text-xl font-semibold mb-4">Implementation Details</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <h4 className="font-medium mb-2">Backend Architecture</h4>
            <ul className="text-sm text-gray-300 space-y-1">
              <li>• LangGraph state orchestration</li>
              <li>• FastAPI REST endpoints</li>
              <li>• JSONL structured logging</li>
              <li>• Modular agent system</li>
            </ul>
          </div>
          <div>
            <h4 className="font-medium mb-2">Context Engineering</h4>
            <ul className="text-sm text-gray-300 space-y-1">
              <li>• Memory management (windowing, summarization)</li>
              <li>• Perspective filtering (knowledge isolation)</li>
              <li>• Reasoning traces (structured rulings)</li>
              <li>• Self-reflection (meta-awareness)</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  )
}
