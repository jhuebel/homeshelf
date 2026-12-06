sub init()
    m.config = ParseJson(ReadAsciiFile("pkg:/config.json"))
    m.menu = m.top.findNode("menu")
    m.logLabel = m.top.findNode("log")
    m.status = m.top.findNode("status")
    m.lines = []
    m.forceTranscode = false
    m.session = invalid
    m.player = invalid
    m.startAt = 0
    m.clock = CreateObject("roTimespan")

    m.tests = []
    content = CreateObject("roSGNode", "ContentNode")
    for each server in m.config.servers
        for each label in m.config.items
            m.tests.push({ base: m.config.servers[server], item: m.config.items[label], name: server + " " + label })
            content.createChild("ContentNode").title = server + "  " + label
        end for
    end for
    m.menu.content = content
    m.menu.observeField("itemSelected", "onSelect")
    m.tick = m.top.findNode("tick")
    m.tick.observeField("fire", "onTick")
    m.menu.setFocus(true)
    showStatus()
    info = CreateObject("roDeviceInfo")
    version = info.GetOSVersion()
    note("Device " + info.GetModel() + ", Roku OS " + version.major + "." + version.minor)
end sub

sub note(text as string)
    print "[spike] "; text
    m.lines.push(text)
    while m.lines.count() > 28
        m.lines.shift()
    end while
    m.logLabel.text = m.lines.join(chr(10))
end sub

sub showStatus()
    mode = "direct play preferred"
    if m.forceTranscode then mode = "forced transcode"
    m.status.text = "ABSRock device tests - " + mode + "  (* toggles)"
end sub

sub onSelect()
    stopPlayback()
    m.test = m.tests[m.menu.itemSelected]
    note("--- " + m.test.name)
    ' Keys must be quoted: unquoted keys are lowercased and the server ignores them.
    body = {
        "deviceInfo": { "deviceId": "absrock-spike", "clientName": "ABSRock", "clientVersion": "0.0.1" },
        "mediaPlayer": "roku",
        "forceTranscode": m.forceTranscode,
        "supportedMimeTypes": ["audio/mpeg", "audio/mp4", "audio/aac", "audio/flac"]
    }
    request("/api/items/" + m.test.item + "/play", FormatJson(body), "onSession")
end sub

sub request(path as string, body as string, callback as string)
    task = CreateObject("roSGNode", "ApiTask")
    task.url = m.test.base + path
    task.token = m.config.token
    task.body = body
    if callback <> "" then task.observeField("result", callback)
    task.control = "RUN"
    m.lastTask = task
end sub

sub onSession(event as object)
    result = event.getData()
    if result.code <> 200
        note("play request failed: " + result.code.toStr() + " " + result.error + " (401 means redeploy)")
        return
    end if
    m.session = ParseJson(result.body)
    m.trackIndex = 0
    m.nodeType = "Audio"
    note("playMethod " + m.session.playMethod.toStr() + ", tracks " + m.session.audioTracks.count().toStr())
    playTrack("Audio", 1.0)
end sub

function trackUrl(track as object) as string
    ' HLS transcodes carry their own URL; direct files use the public session route.
    if track.contentUrl <> invalid and Instr(1, track.contentUrl, ".m3u8") > 0
        return m.test.base + track.contentUrl
    end if
    index = 1
    if track.index <> invalid then index = track.index
    return m.test.base + "/public/session/" + m.session.id + "/track/" + index.toStr()
end function

function streamFormat(track as object) as string
    mime = ""
    if track.mimeType <> invalid then mime = LCase(track.mimeType)
    if Instr(1, mime, "mpegurl") > 0 then return "hls"
    if mime = "audio/mpeg" then return "mp3"
    if mime = "audio/flac" then return "flac"
    return "mp4"
end function

sub removePlayer()
    m.tick.control = "stop"
    if m.player = invalid then return
    m.player.unobserveField("state")
    m.player.control = "stop"
    m.top.removeChild(m.player)
    m.player = invalid
end sub

sub playTrack(nodeType as string, speed as float)
    removePlayer()
    track = m.session.audioTracks[m.trackIndex]
    content = CreateObject("roSGNode", "ContentNode")
    content.url = trackUrl(track)
    content.streamFormat = streamFormat(track)
    if m.startAt > 0 then content.playStart = m.startAt
    m.startAt = 0
    m.player = m.top.createChild(nodeType)
    if nodeType = "Video"
        m.player.translation = [1900, 1060]
        m.player.width = 16
        m.player.height = 16
    end if
    m.player.setCertificatesFile("common:/certs/ca-bundle.crt")
    m.player.initClientCertificates()
    m.player.content = content
    m.player.observeField("state", "onState")
    for each field in ["playbackSpeed", "playbackRate"]
        note(nodeType + " has " + field + ": " + m.player.hasField(field).toStr())
    end for
    m.speed = speed
    m.nodeType = nodeType
    note("track " + (m.trackIndex + 1).toStr() + " as " + content.streamFormat + " on " + nodeType)
    m.clock.mark()
    m.pendingStart = true
    m.player.control = "play"
    m.top.findNode("keys").setFocus(true)
end sub

sub onState()
    state = m.player.state
    note("state " + state + " after " + m.clock.TotalMilliseconds().toStr() + " ms")
    if state = "error"
        note("error " + m.player.errorCode.toStr() + ": " + m.player.errorMsg)
    else if state = "playing"
        if m.pendingStart
            m.pendingStart = false
            if m.speed <> 1.0
                if m.player.hasField("playbackSpeed")
                    m.player.playbackSpeed = m.speed
                else
                    m.player.addField("playbackSpeed", "float", false)
                    m.player.playbackSpeed = m.speed
                    note("playbackSpeed was not built in; added it (probably no effect)")
                end if
                note("requested speed " + Str(m.speed) + ", player reports " + Str(m.player.playbackSpeed))
            end if
        end if
        m.lastPosition = m.player.position
        m.wall = CreateObject("roTimespan")
        m.ticks = 0
        m.tick.control = "start"
    else if state = "finished" and m.trackIndex < m.session.audioTracks.count() - 1
        m.trackIndex = m.trackIndex + 1
        playTrack(m.nodeType, m.speed)
    end if
end sub

sub onTick()
    if m.player = invalid then return
    m.status.text = "FILE " + (m.trackIndex + 1).toStr() + " of " + m.session.audioTracks.count().toStr() + "   " + Int(m.player.position).toStr() + " / " + Int(m.player.duration).toStr() + " s   " + m.player.state + "   " + m.nodeType + " speed " + Str(m.speed)
    m.ticks = m.ticks + 1
    if m.ticks mod 5 <> 0 then return
    if m.player.state <> "playing"
        note("still " + m.player.state + " at " + Int(m.player.position).toStr() + " s")
        return
    end if
    elapsed = m.wall.TotalMilliseconds() / 1000
    rate = (m.player.position - m.lastPosition) / elapsed
    note("pos " + Int(m.player.position).toStr() + " / " + Int(m.player.duration).toStr() + " s, measured rate " + Left(Str(rate), 5))
    m.lastPosition = m.player.position
    m.wall.mark()
end sub

sub seekBy(seconds as integer)
    if m.player = invalid then return
    target = m.player.position + seconds
    if target < 0 then target = 0
    note("seek to " + Int(target).toStr() + " s")
    m.clock.mark()
    m.player.seek = target
end sub

sub changeTrack(delta as integer)
    if m.session = invalid then return
    index = m.trackIndex + delta
    if index < 0 or index >= m.session.audioTracks.count() then return
    m.trackIndex = index
    playTrack(m.nodeType, m.speed)
end sub

sub stopPlayback()
    removePlayer()
    if m.session <> invalid then request("/api/session/" + m.session.id + "/close", "{}", "")
    m.session = invalid
end sub

sub changeSpeed(faster as boolean)
    speeds = [0.75, 1.0, 1.25, 1.5, 1.75, 2.0]
    index = 0
    for i = 0 to speeds.count() - 1
        if Abs(speeds[i] - m.speed) < 0.01 then index = i
    end for
    if faster and index < speeds.count() - 1 then index = index + 1
    if not faster and index > 0 then index = index - 1
    nextSpeed = speeds[index]
    if Abs(nextSpeed - m.speed) < 0.01 then return
    ' Live changes were ignored on the device, so restart the player at the same spot.
    m.startAt = Int(m.player.position)
    note("restart at " + m.startAt.toStr() + " s with speed " + Str(nextSpeed))
    playTrack("Video", nextSpeed)
end sub

function onKeyEvent(key as string, press as boolean) as boolean
    if not press then return false
    print "[spike] key "; key
    if key = "right" and m.player <> invalid and m.session.audioTracks.count() > 1
        ' multi-file books: jump close to the end of this file to watch the hand-over
        remaining = Int(m.player.duration - m.player.position)
        if remaining > 20
            seekBy(remaining - 15)
        else
            note("already near the end; wait for the next file")
        end if
    else if key = "right"
        seekBy(600)
    else if key = "left"
        seekBy(-600)
    else if key = "fastforward"
        changeTrack(1)
    else if key = "rewind"
        changeTrack(-1)
    else if key = "play" and m.player <> invalid
        if m.player.state = "paused"
            m.player.control = "resume"
        else
            m.player.control = "pause"
        end if
    else if (key = "up" or key = "down") and m.player <> invalid and m.nodeType = "Video"
        ' Roku keeps * for its own menu during Video playback, so speed uses up/down
        changeSpeed(key = "up")
    else if key = "options"
        m.forceTranscode = not m.forceTranscode
        showStatus()
    else if key = "replay" and m.session <> invalid
        playTrack("Video", 1.5)
    else if key = "back" and m.session <> invalid
        stopPlayback()
        showStatus()
        m.menu.setFocus(true)
        note("stopped")
    else
        return false
    end if
    return true
end function
