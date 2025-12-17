'use client'

import { useState, useEffect, useRef } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import axios from 'axios'
import { FileText, Filter, Download, Terminal } from 'lucide-react'
import { cn, animations } from '@/lib/utils'

interface LogViewerProps {
  sessionId: string
  compact?: boolean
  refreshTrigger?: number
}

interface LogEntry {
  id: string
  timestamp: string
  turn: number
  event_type: string
  actor: string
  message: string
  tags: string[]
}

export default function LogViewer({ sessionId, compact = false, refreshTrigger = 0 }: LogViewerProps) {
  const [logs, setLogs] = useState<LogEntry[]>([])
  const [loading, setLoading] = useState(false)
  const [filter, setFilter] = useState<string>('all')
  const [limit, setLimit] = useState(20)
  const logsEndRef = useRef<HTMLDivElement>(null)

  const loadLogs = async () => {
    if (!sessionId) return

    setLoading(true)
    try {
      const response = await axios.get(`http://localhost:8000/api/games/${sessionId}/logs`, {
        params: { limit }
      })
      setLogs(response.data.logs || [])
    } catch (error) {
      console.error('Failed to load logs:', error)
    } finally {
      setLoading(false)
    }
  }

  // Use local logs
  const logsToUse = logs

  // Auto-scroll to bottom when logs change
  useEffect(() => {
    if (logsEndRef.current) {
      logsEndRef.current.scrollIntoView({ behavior: 'smooth' })
    }
  }, [logsToUse])

  // Play notification sound for new logs
  useEffect(() => {
    if (logs.length > 0) {
      // Subtle notification for new activity
      try {
        const audioContext = new (window.AudioContext || (window as any).webkitAudioContext)()
        if (audioContext && audioContext.state === 'suspended') {
          audioContext.resume()
        }

        if (audioContext) {
          const oscillator = audioContext.createOscillator()
          const gainNode = audioContext.createGain()

          oscillator.connect(gainNode)
          gainNode.connect(audioContext.destination)

          oscillator.frequency.value = 600
          oscillator.type = 'sine'

          gainNode.gain.setValueAtTime(0.05, audioContext.currentTime)
          gainNode.gain.exponentialRampToValueAtTime(0.001, audioContext.currentTime + 0.15)

          oscillator.start(audioContext.currentTime)
          oscillator.stop(audioContext.currentTime + 0.15)
        }
      } catch (e) {
        // Silently fail if audio is not supported
      }
    }
  }, [logs.length])

  useEffect(() => {
    loadLogs()
  }, [sessionId, limit, refreshTrigger])

  const filteredLogs = logsToUse.filter(log => {
    if (filter === 'all') return true
    return log.event_type === filter || log.tags.includes(filter)
  })

  // Enhanced action emoji and narrative flair function
  const getActionEmoji = (message: string, eventType: string) => {
    const lowerMsg = message.toLowerCase()
    if (lowerMsg.includes('attack') || lowerMsg.includes('fight') || lowerMsg.includes('strike')) return '⚔️'
    if (lowerMsg.includes('cast') || lowerMsg.includes('spell') || lowerMsg.includes('magic')) return '🔮'
    if (lowerMsg.includes('move') || lowerMsg.includes('walk') || lowerMsg.includes('run')) return '🏃'
    if (lowerMsg.includes('talk') || lowerMsg.includes('speak') || lowerMsg.includes('say')) return '💬'
    if (lowerMsg.includes('search') || lowerMsg.includes('look') || lowerMsg.includes('examine')) return '🔍'
    if (lowerMsg.includes('open') || lowerMsg.includes('unlock')) return '🔓'
    if (lowerMsg.includes('close') || lowerMsg.includes('lock')) return '🔒'
    if (lowerMsg.includes('take') || lowerMsg.includes('grab') || lowerMsg.includes('pick')) return '🤲'
    if (lowerMsg.includes('use') || lowerMsg.includes('drink') || lowerMsg.includes('eat')) return '🧪'
    if (lowerMsg.includes('hide') || lowerMsg.includes('sneak')) return '🥷'
    if (lowerMsg.includes('climb') || lowerMsg.includes('jump')) return '🧗'
    return getEventIcon(eventType)
  }

  // Add narrative flair to make logs more engaging
  const getNarrativeFlair = (log: LogEntry) => {
    const timestamp = new Date(log.timestamp).getTime()
    const now = Date.now()
    const age = now - timestamp

    // Recent logs get more dramatic presentation
    if (age < 5000) return 'animate-pulse bg-accent-primary/10 border-accent-primary/30'
    if (age < 15000) return 'bg-accent-secondary/5 border-accent-secondary/20'
    return 'bg-background-elevated/30 border-border-secondary/50'
  }

  // Add contextual status indicators
  const getStatusIndicator = (log: LogEntry) => {
    const timestamp = new Date(log.timestamp).getTime()
    const now = Date.now()
    const age = now - timestamp

    if (age < 2000) return { icon: '🔴', text: 'LIVE', color: 'text-red-400' }
    if (age < 10000) return { icon: '🟡', text: 'RECENT', color: 'text-yellow-400' }
    if (age < 30000) return { icon: '🟢', text: 'FRESH', color: 'text-green-400' }
    return { icon: '⚪', text: 'ARCHIVED', color: 'text-gray-400' }
  }

  const getEventIcon = (eventType: string) => {
    const icons: Record<string, string> = {
      'action': '⚔️',
      'narrative': '📜',
      'system': '⚙️',
      'error': '❌',
      'success': '✅',
      'warning': '⚠️',
      'info': 'ℹ️',
      'combat': '🗡️',
      'magic': '🔮',
      'movement': '🏃',
      'dialogue': '💬',
      'discovery': '🔍',
      'challenge': '🎯'
    }
    return icons[eventType] || '📝'
  }

  const eventTypes = Array.from(new Set(logs.map(log => log.event_type)))
  const allTags = Array.from(new Set(logs.flatMap(log => log.tags)))

  const downloadLogs = () => {
    const logText = filteredLogs.map(log =>
      `[${log.timestamp}] Turn ${log.turn} | ${log.event_type.toUpperCase()} | ${log.actor}: ${log.message}`
    ).join('\n')

    const blob = new Blob([logText], { type: 'text/plain' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `dnd-session-${sessionId}-logs.txt`
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(url)
  }

  if (compact) {
    return (
      <motion.div className="flex flex-col" {...animations.fadeIn}>
        {/* Compact Log Entries - Full Height with Auto Scroll */}
        <div className="p-3 space-y-2 scrollbar-thin scrollbar-thumb-accent-primary/30 scrollbar-track-background-surface">
          {loading ? (
            <div className="flex items-center justify-center py-8">
              <div className="w-4 h-4 border-2 border-accent-primary/30 border-t-accent-primary rounded-full animate-spin" />
            </div>
          ) : filteredLogs.length === 0 ? (
            <div className="text-center py-8 text-text-muted text-xs">
              <Terminal className="w-8 h-8 mx-auto mb-2 opacity-30" />
              <p>No activity yet</p>
            </div>
          ) : (
            <div className="space-y-2">
              {filteredLogs.map((log, index) => {
                const status = getStatusIndicator(log)
                const isRecent = status.icon === '🔴' || status.icon === '🟡'
                return (
                  <motion.div
                    key={log.id}
                    className={`${getNarrativeFlair(log)} rounded-lg p-3 text-xs transition-all duration-300 hover:scale-[1.02] hover:shadow-lg ${isRecent ? 'ring-2 ring-accent-primary/30' : ''}`}
                    initial={isRecent ? { opacity: 0, x: -20, scale: 0.8, backgroundColor: 'rgba(59, 130, 246, 0.1)' } : { opacity: 0, x: 10, scale: 0.95 }}
                    animate={isRecent ? {
                      opacity: 1,
                      x: 0,
                      scale: [0.8, 1.05, 1],
                      backgroundColor: getNarrativeFlair(log).includes('accent-primary') ? 'rgba(59, 130, 246, 0.05)' : undefined
                    } : { opacity: 1, x: 0, scale: 1 }}
                    transition={{
                      delay: index * 0.05,
                      type: "spring",
                      stiffness: isRecent ? 200 : 100,
                      damping: 15
                    }}
                    whileHover={{
                      scale: 1.03,
                      boxShadow: "0 8px 25px rgba(0,0,0,0.15)"
                    }}
                  >
                    <div className="flex items-start gap-3">
                      {/* Action Icon with Glow Effect */}
                      <motion.div
                        className="flex-shrink-0 w-8 h-8 rounded-full bg-background-surface/80 flex items-center justify-center border border-border-primary/30"
                        animate={status.icon === '🔴' ? {
                          boxShadow: [
                            '0 0 0 0 rgba(239, 68, 68, 0.4)',
                            '0 0 0 8px rgba(239, 68, 68, 0)',
                            '0 0 0 0 rgba(239, 68, 68, 0.4)'
                          ]
                        } : {}}
                        transition={{ duration: 2, repeat: Infinity }}
                      >
                        <span className="text-base">{getActionEmoji(log.message, log.event_type)}</span>
                      </motion.div>

                      <div className="flex-1 min-w-0">
                        {/* Header with Actor and Status */}
                        <div className="flex items-center justify-between mb-2">
                          <div className="flex items-center gap-2">
                            <motion.span
                              className="text-accent-primary font-bold text-xs bg-accent-primary/10 px-2 py-1 rounded-full border border-accent-primary/20"
                              whileHover={{ scale: 1.05 }}
                            >
                              {log.actor}
                            </motion.span>
                            <span className={`text-xs font-medium ${status.color} flex items-center gap-1`}>
                              <span className="text-sm">{status.icon}</span>
                              {status.text}
                            </span>
                          </div>
                          <span className="text-text-muted text-xs opacity-70 font-mono">
                            {log.timestamp.split('T')[1]?.slice(0, 5) || 'now'}
                          </span>
                        </div>

                        {/* Enhanced Message with Better Typography */}
                        <motion.p
                          className="text-text-primary leading-relaxed break-words text-xs font-medium"
                          initial={{ opacity: 0.8 }}
                          animate={{ opacity: 1 }}
                          transition={{ delay: index * 0.08 }}
                        >
                          {log.message.length > 80 ? log.message.substring(0, 80) + '...' : log.message}
                        </motion.p>

                        {/* Event Type Badge */}
                        <div className="flex items-center gap-2 mt-2">
                          <span className={cn(
                            "text-xs px-2 py-1 rounded-full font-bold",
                            log.event_type === 'gm_narration' && "bg-accent-primary/20 text-accent-primary border border-accent-primary/30",
                            log.event_type === 'player_action' && "bg-accent-secondary/20 text-accent-secondary border border-accent-secondary/30",
                            log.event_type === 'state_update' && "bg-status-warning/20 text-status-warning border border-status-warning/30"
                          )}>
                            {log.event_type.replace('_', ' ').toUpperCase()}
                          </span>
                          {log.tags.length > 0 && (
                            <div className="flex gap-1">
                              {log.tags.slice(0, 2).map(tag => (
                                <span key={tag} className="text-xs bg-background-surface/50 text-text-muted px-2 py-1 rounded border border-border-secondary">
                                  #{tag}
                                </span>
                              ))}
                            </div>
                          )}
                        </div>
                      </div>
                    </div>
                  </motion.div>
                )
              })}
              <div ref={logsEndRef} />
            </div>
          )}
        </div>
      </motion.div>
    )
  }

  return (
    <motion.div
      className="bg-background-surface border border-border-primary rounded-lg overflow-hidden relative spell-console"
      {...animations.fadeIn}
    >
      {/* Ambient magic effect */}
      <div className="absolute inset-0 gradient-arcane opacity-20 pointer-events-none" />

      {/* Header */}
      <div className="relative z-10 p-6 border-b border-border-primary bg-background-elevated/50">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-accent-primary/20 rounded-lg flex items-center justify-center">
              <Terminal className="w-5 h-5 text-accent-primary" />
            </div>
            <div>
              <h2 className="text-xl font-semibold text-text-primary flex items-center gap-2">
                💻 System Core
                <span className="text-xs bg-accent-secondary/20 text-accent-secondary px-2 py-1 rounded-full border border-accent-secondary/50">
                  Challenge 1 & 4: Neural Logging
                </span>
              </h2>
              <p className="text-text-muted text-sm">
                Neural network activity and system diagnostics
              </p>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <motion.button
              onClick={downloadLogs}
              className="px-4 py-2 bg-accent-secondary hover:bg-accent-secondary-hover text-text-primary rounded-lg font-medium transition-all duration-200 flex items-center gap-2"
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
            >
              <Download className="w-4 h-4" />
              Download
            </motion.button>
            <motion.button
              onClick={loadLogs}
              disabled={loading}
              className="p-2 bg-background-elevated hover:bg-background-surface border border-border-secondary rounded-lg transition-colors"
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
            >
              <FileText className={`w-5 h-5 text-text-secondary ${loading ? 'animate-spin' : ''}`} />
            </motion.button>
          </div>
        </div>
      </div>

      {/* Filters */}
      <div className="relative z-10 px-6 py-4 border-b border-border-primary bg-background-surface/30">
        <div className="flex flex-wrap gap-4">
          <div className="flex items-center gap-3">
            <Filter className="w-4 h-4 text-accent-primary" />
            <span className="text-sm font-medium text-text-primary">Filter:</span>
            <select
              value={filter}
              onChange={(e) => setFilter(e.target.value)}
              className="px-3 py-2 bg-background-elevated border border-border-secondary rounded-lg text-text-primary text-sm focus:outline-none focus:ring-2 focus:ring-accent-primary/50"
            >
              <option value="all">All Events</option>
              <optgroup label="Event Types" className="text-text-secondary">
                {eventTypes.map(type => (
                  <option key={type} value={type} className="text-text-primary">{type}</option>
                ))}
              </optgroup>
              <optgroup label="Tags" className="text-text-secondary">
                {allTags.map(tag => (
                  <option key={tag} value={tag} className="text-text-primary">#{tag}</option>
                ))}
              </optgroup>
            </select>
          </div>

          <div className="flex items-center gap-3">
            <span className="text-sm font-medium text-text-primary">Limit:</span>
            <select
              value={limit}
              onChange={(e) => setLimit(Number(e.target.value))}
              className="px-3 py-2 bg-background-elevated border border-border-secondary rounded-lg text-text-primary text-sm focus:outline-none focus:ring-2 focus:ring-accent-primary/50"
            >
              <option value={10}>10</option>
              <option value={20}>20</option>
              <option value={50}>50</option>
              <option value={100}>100</option>
            </select>
          </div>
        </div>
      </div>

      {/* Log Entries - Terminal Style */}
      <div className="relative z-10 max-h-96 overflow-y-auto p-6 font-mono text-sm">
        {loading ? (
          <div className="flex items-center justify-center py-12">
            <div className="w-8 h-8 border-2 border-accent-primary/30 border-t-accent-primary rounded-full animate-spin" />
            <span className="ml-3 text-text-muted">Loading spell logs...</span>
          </div>
        ) : filteredLogs.length === 0 ? (
          <div className="text-center py-12 text-text-muted">
            <Terminal className="w-16 h-16 mx-auto mb-4 opacity-30" />
            <p className="text-lg">No spell logs found</p>
            <p className="text-sm mt-2">The arcane console awaits your commands...</p>
          </div>
        ) : (
          <div className="space-y-3">
            {filteredLogs.map((log, index) => (
              <motion.div
                key={log.id}
                className="bg-background-deep/50 border border-border-secondary rounded-lg p-4 hover:bg-background-elevated/30 transition-colors"
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: index * 0.02 }}
              >
                {/* Terminal-style log line */}
                <div className="flex items-start gap-3">
                  <span className="text-accent-primary font-bold shrink-0">[LOG]</span>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 mb-2 flex-wrap">
                      <span className="text-text-muted">
                        {new Date(log.timestamp).toLocaleTimeString('en-US', {
                          hour12: false,
                          hour: '2-digit',
                          minute: '2-digit',
                          second: '2-digit'
                        })}
                      </span>
                      <span className="text-accent-secondary">Turn {log.turn}</span>
                      <span className={cn(
                        "px-2 py-1 rounded text-xs font-bold",
                        log.event_type === 'gm_narration' ? 'bg-accent-primary/20 text-accent-primary' :
                        log.event_type === 'player_action' ? 'bg-accent-secondary/20 text-accent-secondary' :
                        log.event_type === 'state_update' ? 'bg-status-warning/20 text-status-warning' :
                        'bg-text-muted/20 text-text-muted'
                      )}>
                        [{log.event_type.toUpperCase()}]
                      </span>
                      <span className="text-accent-primary font-semibold">
                        {log.actor}:
                      </span>
                    </div>
                    <p className="text-text-primary leading-relaxed break-words">
                      {log.message}
                    </p>
                    {log.tags.length > 0 && (
                      <div className="flex gap-2 mt-3 flex-wrap">
                        {log.tags.map(tag => (
                          <span
                            key={tag}
                            className="text-xs bg-accent-primary/10 text-accent-primary px-2 py-1 rounded border border-accent-primary/30"
                          >
                            #{tag}
                          </span>
                        ))}
                      </div>
                    )}
                  </div>
                </div>
              </motion.div>
            ))}
          </div>
        )}
      </div>

      {/* Footer */}
      <div className="relative z-10 px-6 py-4 border-t border-border-primary bg-background-elevated/30">
        <div className="flex items-center justify-between text-sm">
          <span className="text-text-muted font-mono">
            <span className="text-accent-primary">[INFO]</span> Showing {filteredLogs.length} of {logs.length} spell entries
          </span>
          <div className="flex items-center gap-2">
            <div className="w-2 h-2 bg-accent-secondary rounded-full animate-pulse" />
            <span className="text-text-muted">Console active</span>
          </div>
        </div>
      </div>
    </motion.div>
  )
}
