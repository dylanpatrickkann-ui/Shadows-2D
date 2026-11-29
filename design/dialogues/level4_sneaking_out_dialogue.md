# Level 4: Sneaking Out - dialogue draft

Status: working draft accepted for now; user edits and engine integration pending.
Level: `level4_sneaking_out`.
Speakers: Alex, Darcy, Evan (text message), narrator.
Structure: three conversations connected by playable actions, followed by escape barks.
Choices shape Alex's attitude while preserving the scene's outcome. Branch labels below are design labels, not registered engine IDs. No gameplay flags or engine effects are implemented here.

## 1. The interruption

Triggered after Alex examines the stereo.

ALEX: I swear, if it's...

*He turns the tuning apparatus beneath the lamp.*

ALEX: Yep. Variable capacitor. Easiest fix in the world.

ALEX: Three-dollar part. Several-thousand-dollar stereo. And they just tossed it.

ALEX: Fuckin' rich people.

*Footsteps approach outside.*

ALEX: Shit.

Playable beat: Open the window and grab the bodyspray. Darcy enters as Alex sprays, catching the plume in her face.

DARCY: What the hell was that?!

ALEX: Oh. I thought you were Mom.

*He turns the bottle around and sprays himself.*

DARCY: It reeks in here. Have you been smoking inside **again**?

| Alex's response | Next |
|---|---|
| "Keep your voice down!" | A |
| "Where else am I supposed to do it? Outside?" | B |
| "Nah. That's the stereo." | C |

### A - Keep it down

DARCY: Then stop giving me reasons to raise it.

ALEX: Door's open. C'mon.

DARCY: I noticed. I could smell your room before I got here.

Next: The smell.

### B - Outside?

DARCY: Yes, Alex. Outside. Where the rest of the air is.

ALEX: I'd be out there all freakin' day.

DARCY: You understand how that makes this worse, right?

Next: The smell.

### C - Blame the stereo

DARCY: Your stereo smells like weed?

ALEX: Found it in the trash. Could've had a whole life before me.

DARCY: Alex.

ALEX: Alright. Tough crowd.

Next: The smell.

### The smell

DARCY: I don't want to deal with it. Are you growing it or something?

ALEX: Not here.

*Darcy stares at him.*

ALEX: Chill.

DARCY: I can smell it out in the hall.

| Alex's response | Next |
|---|---|
| "Then close the door." | D |
| *Give the room another spray.* | E |
| "You gonna tell her?" | F |

### D - Close the door

DARCY: If I can smell it, so can she.

ALEX: That's what the spray's for.

DARCY: Now it smells like weed wearing cheap cologne.

Next: Your turn.

### E - More spray

*Alex squeezes the nozzle.*

DARCY: Stop doing that!

ALEX: What? I'm addressing your concerns.

DARCY: You're giving my concerns a headache.

Next: Your turn.

### F - Tell Mom?

DARCY: I shouldn't have to. You've practically put up a sign.

ALEX: So that's a no?

DARCY: That's a "get your shit together."

Next: Your turn.

### Your turn

DARCY: Anyway, she needs a hand behind the bar.

DARCY: And no bitching about it this time. It's your turn.

| Alex's response | Darcy's reply |
|---|---|
| "I'm in the middle of something." | "Great. It'll still be broken when you get back." |
| "Five minutes." | "Actual minutes, Alex." |
| "Yeah. Alright." | "Thank you. Try saying that to her sometime." |

All choices continue:

*Darcy leaves. Alex closes the door.*

ALEX: Three-dollar capacitor. That's all I wanted.

End conversation.

## 2. Evan's message

Alex's phone beeps. Reading it is a separate interaction.

NARRATOR: *A message from Evan.*

EVAN - TEXT: Sweet gig. Five thousand bucks. Study for people who use you-know-what.

ALEX: Five thousand?

| Response | Alex's line |
|---|---|
| *Read the amount again.* | "Yep. Still five thousand. Holy shit." |
| *Look at the broken stereo.* | "Could buy the part. Could buy the whole fucking stereo." |
| *Glance toward the bedroom door.* | "Cleaning glasses can wait. This is, like... employment." |

All choices continue to Decision.

### Decision

ALEX: Few hours. Get paid. Help Mom tomorrow.

ALEX: Everybody wins.

End interaction.

Playable objective: Collect the hoodie and skateboard, then speak to Darcy.

## 3. "You didn't see me."

*Darcy stands before her mirror, comparing two dresses. Alex appears in her doorway with his board.*

ALEX: Yo.

DARCY: What?

ALEX: You didn't see me.

DARCY: What?

ALEX: Before. When you went to my room. Just now. You didn't see me.

DARCY: Gods, Alex-

| Alex's response | Next |
|---|---|
| "Yo, you owe me for last week." | G |
| "Something came up. Actual money." | H |
| "I'll help her tomorrow. Promise." | I |

### G - The debt

DARCY: Okay, then you owe me for the last twenty years.

ALEX: Deal. Like I said, you didn't see me.

DARCY: That is not how owing someone works.

Next: Leaving.

### H - Actual money

DARCY: Doing what?

ALEX: A study. Evan found it. Five thousand.

*She lowers one of the dresses.*

DARCY: Five thousand for what kind of study?

ALEX: Dunno. We're gonna find out.

DARCY: That's the part you're supposed to find out **before** you agree.

ALEX: Haven't agreed yet. See? Responsible.

Next: Leaving.

### I - Tomorrow

DARCY: You said that last time.

ALEX: Yeah, well. This is this time.

DARCY: She needs you today.

ALEX: And tomorrow she gets the deluxe version. Restocking. Cleaning. Whatever she wants.

DARCY: Does the deluxe version show up?

Next: Leaving.

### Leaving

DARCY: I'm not doing your shift.

| Alex's response | Darcy's reply |
|---|---|
| "I'm not asking you to." | "You're leaving me here. What do you think happens?" |
| "Just tell her I'm gone." | "You can tell her yourself." |
| "I'll make it up to you." | "Put it on my account. Apparently I've got twenty years of credit." |

All choices continue to The getaway.

### The getaway

ALEX: Love you. Didn't see me.

DARCY: Alex-

*He disappears from the doorway before she can finish.*

End conversation.

## 4. The escape

Short barks around playable movement. Keep the last moment unbranched.

### At the window

ALEX: Alright. Easy.

### After the dumpster lid collapses

ALEX: Fuck!

*He hauls himself over the edge.*

ALEX: Of course. Trash goes in the trash can.

*He kicks a greasy wrapper from his heel.*

ALEX: Good luck covering that up with bodyspray. Man...

### In the alley

ALEX: Darcy missed me. Was in the bathroom. Didn't know Mom needed help.

*He takes out his phone.*

Optional interaction - turn the phone off:

ALEX: Battery died. Tragic.

### After mounting the board

ALEX: Me, my board, Evan...

ALEX: And money **and** drugs.

*He laughs.*

ALEX: Help her tomorrow. Make it up to her.

ALEX: Not like last time.

*He stops pushing. The board rolls until its momentum runs out. Alex plants his back foot and looks toward home.*

ALEX: Yeah. This'll be different.

*He kicks off again.*

End scene.
