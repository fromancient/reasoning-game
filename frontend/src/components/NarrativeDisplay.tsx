'use client'

import { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import axios from 'axios'
import { ScrollText, Eye, EyeOff } from 'lucide-react'
import { cn, animations, formatTimestamp } from '@/lib/utils'

interface NarrativeDisplayProps {
  sessionId?: string
  sceneDescription: string
  perspectiveConfig?: {
    color: string
    emoji: string
    label: string
    description: string
  }
  sharedLogs?: any[]
  loading?: boolean
}

interface NarrativeMessage {
  id: string
  timestamp: string
  turn: number
  event_type: string
  actor: string
  message: string
  tags: string[]
  visible_to?: string[]
}

export default function NarrativeDisplay({
  sessionId,
  sceneDescription,
  perspectiveConfig,
  sharedLogs = [],
  loading = false
}: NarrativeDisplayProps) {
  // Convert shared logs to narrative messages, filtering for narrative-relevant events
  const messages = sharedLogs.filter((log: any) =>
    ['gm_resolution', 'player_action', 'state_update', 'scene_change'].includes(log.event_type)
  )

  // Add current scene description as a "live" message if no recent messages
  const displayMessages = messages.length > 0 ? messages : [
    {
      id: 'current-scene',
      timestamp: new Date().toISOString(),
      turn: 0,
      event_type: 'scene_description',
      actor: 'GM',
      message: sceneDescription || "The arcane mists swirl, awaiting the first step of your legendary journey...",
      tags: ['current', 'scene'],
      visible_to: ['all']
    }
  ]

  const getMessageStyle = (eventType: string) => {
    switch (eventType) {
      case 'gm_resolution':
        return 'message-gm'
      case 'player_action':
        return 'message-player'
      case 'scene_description':
        return 'message-system'
      default:
        return 'message-system'
    }
  }

  const getVisibilityIcon = (visibleTo?: string[]) => {
    if (!visibleTo || visibleTo.includes('all') || visibleTo.includes('GM')) {
      return <Eye className="w-3 h-3 text-accent-secondary" />
    }
    if (visibleTo.includes(perspectiveConfig?.label.toLowerCase() || '')) {
      return <Eye className="w-3 h-3 text-accent-primary" />
    }
    return <EyeOff className="w-3 h-3 text-text-muted" />
  }

  return (
    <motion.div
      className="bg-background-elevated border border-border-secondary rounded-lg overflow-hidden relative"
      {...animations.fadeIn}
    >
      {/* Ambient magic effect */}
      <div className="absolute inset-0 gradient-mythic opacity-5 pointer-events-none" />

      {/* Header */}
      <div className="relative z-10 px-6 py-4 border-b border-border-primary bg-background-surface/50">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 bg-accent-primary/20 rounded-lg flex items-center justify-center">
            <ScrollText className="w-4 h-4 text-accent-primary" />
          </div>
          <div>
            <h3 className="text-lg font-semibold text-text-primary flex items-center gap-2">
              📊 Neural Feed
              {perspectiveConfig && (
                <span className="text-sm text-text-muted">
                  through {perspectiveConfig.emoji} {perspectiveConfig.label} matrix
                </span>
              )}
            </h3>
            <p className="text-text-muted text-sm">
              {messages.length > 0 ? `${messages.length} events logged` : 'Adventure begins...'}
            </p>
          </div>
        </div>
      </div>

      {/* Messages Container */}
      <div className="relative z-10 max-h-[400px] overflow-y-auto p-6 space-y-4">
        <AnimatePresence>
          {loading ? (
            <motion.div
              className="flex items-center justify-center py-8"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
            >
              <div className="w-6 h-6 border-2 border-accent-primary/30 border-t-accent-primary rounded-full animate-spin" />
              <span className="ml-3 text-text-muted">Loading narrative...</span>
            </motion.div>
          ) : (
            displayMessages.map((message, index) => (
              <motion.div
                key={message.id}
                className={cn(
                  "relative p-4 rounded-lg border-l-4 transition-all duration-200",
                  getMessageStyle(message.event_type)
                )}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.05 }}
              >
                {/* Message Header */}
                <div className="flex items-start justify-between mb-2">
                  <div className="flex items-center gap-3">
                    <div className="flex items-center gap-2">
                      <span className="text-sm font-mono text-text-muted">
                        {formatTimestamp(message.timestamp)}
                      </span>
                      <span className="text-xs bg-background-surface/80 text-text-secondary px-2 py-1 rounded">
                        Turn {message.turn}
                      </span>
                    </div>

                    {/* Visibility Indicators - Challenge 2: Secrets & Lies */}
                    {message.visible_to && (
                      <div className="flex items-center gap-2">
                        <div className="flex items-center gap-1">
                          {message.visible_to.includes('all') || message.visible_to.includes('GM') ? (
                            <>
                              <Eye className="w-3 h-3 text-accent-primary" />
                              <span className="text-xs text-accent-primary">All</span>
                            </>
                          ) : (
                            <div className="flex items-center gap-1">
                              {message.visible_to.map((viewer, index) => (
                                <span key={index} className="text-xs" title={`Visible to ${viewer}`}>
                                  {viewer === 'GM' && '🧙'}
                                  {viewer.toLowerCase() === 'throg' && '🛡️'}
                                  {viewer.toLowerCase() === 'elara' && '🧝'}
                                </span>
                              ))}
                            </div>
                          )}
                        </div>
                        <span className="text-xs bg-background-surface/50 text-text-muted px-2 py-1 rounded border border-border-secondary">
                          {message.visible_to.includes('all') ? 'Public' :
                           message.visible_to.length === 1 && message.visible_to[0] === 'GM' ? 'GM Only' :
                           `Private`}
                        </span>
                      </div>
                    )}
                  </div>

                  {/* Actor Badge */}
                  <motion.div
                    className={cn(
                      "px-3 py-1 rounded-full text-xs font-medium",
                      message.event_type === 'gm_resolution'
                        ? "bg-accent-primary/20 text-accent-primary"
                        : message.event_type === 'player_action'
                        ? "bg-accent-secondary/20 text-accent-secondary"
                        : "bg-status-warning/20 text-status-warning"
                    )}
                    whileHover={{ scale: 1.05 }}
                  >
                    {message.event_type === 'gm_resolution' && '🤖'}
                    {message.event_type === 'player_action' && '⚡'}
                    {message.event_type === 'scene_description' && '🔥'}
                    {message.actor}
                  </motion.div>
                </div>

                {/* Message Content */}
                <div className="text-text-primary leading-relaxed">
                  {message.message}
                </div>

                {/* Tags */}
                {message.tags.length > 0 && (
                  <div className="flex gap-2 mt-3">
                    {message.tags.map((tag) => (
                      <span
                        key={tag}
                        className="text-xs bg-background-surface/50 text-text-muted px-2 py-1 rounded border border-border-secondary"
                      >
                        #{tag}
                      </span>
                    ))}
                  </div>
                )}
              </motion.div>
            ))
          )}
        </AnimatePresence>
      </div>

      {/* Auto-scroll indicator */}
      {messages.length > 5 && (
        <div className="relative z-10 px-6 pb-4 text-center">
          <button
            onClick={() => {
              const container = document.querySelector('.overflow-y-auto')
              container?.scrollTo({ top: container.scrollHeight, behavior: 'smooth' })
            }}
            className="text-xs text-text-muted hover:text-accent-primary transition-colors"
          >
            Scroll to latest ↓
          </button>
        </div>
      )}
    </motion.div>
  )
}
