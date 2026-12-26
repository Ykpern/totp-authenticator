"""One-time-code replay prevention policy and clock-window accounting."""

from collections import defaultdict

class ReplayGuard:
    def __init__(self, step=30, window=1):
        self.step,self.window=step,window
        self.accepted=defaultdict(set)
    def accept(self, account, issued, checked, valid):
        expected,actual=issued//self.step,checked//self.step
        consumed=self.accepted[account]
        if not valid: return "invalid"
        if abs(expected-actual)>self.window: return "expired"
        if expected in consumed: return "replay"
        consumed.add(expected)
        return "accepted"

def analyze(data):
    guard=ReplayGuard()
    outcomes=[]
    for case in data["cases"]:
        status=guard.accept("demo",case["issued"],case["checked"],not case.get("invalid",False))
        outcomes.append({"status":status,"clock_delta_seconds":case["checked"]-case["issued"]})
    return {"checks":outcomes,"accepted":sum(x["status"]=="accepted" for x in outcomes)}
