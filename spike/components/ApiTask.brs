sub init()
    m.top.functionName = "doRequest"
end sub

sub doRequest()
    http = CreateObject("roUrlTransfer")
    port = CreateObject("roMessagePort")
    http.SetMessagePort(port)
    http.SetUrl(m.top.url)
    http.SetCertificatesFile("common:/certs/ca-bundle.crt")
    http.InitClientCertificates()
    http.AddHeader("Authorization", "Bearer " + m.top.token)
    http.AddHeader("Content-Type", "application/json")
    http.RetainBodyOnError(true)
    result = { code: 0, body: "", error: "request did not start" }
    if http.AsyncPostFromString(m.top.body)
        msg = wait(30000, port)
        if type(msg) = "roUrlEvent"
            result = { code: msg.GetResponseCode(), body: msg.GetString(), error: msg.GetFailureReason() }
        else
            http.AsyncCancel()
            result.error = "timed out"
        end if
    end if
    m.top.result = result
end sub
